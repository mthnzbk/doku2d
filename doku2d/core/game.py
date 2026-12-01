from collections import deque
from weakref import WeakKeyDictionary
from pathlib import Path
from contextlib import contextmanager
import re
import os
import sys
from math import floor, isfinite
from time import perf_counter, sleep
from sfml.graphics import Color, Image, Rect, RenderStates, Sprite, Transform, View
from sfml.system import Clock, Vector2
from sfml.window import Event, VideoMode
from .canvas import Canvas
from .entity import Entity
from .resource import Resources
from .storage import SaveStore, Settings
from .scope import EntityScope
from .signal import Signal
from .singleton import Services, instantiate
from .input import Input, Key
from .debug import DebugOverlay
from .localization import Localization


class Game:
    """A flat object registry, frame loop and renderer owned by one game."""
    object_added = Signal()
    object_removed = Signal()
    updated = Signal()
    physics_updated = Signal()
    suspending = Signal()
    resumed = Signal()

    def __init__(self, title="Doku2D", size=(960, 540), *, fps_limit=60,
                 physics_fps=60, services=None, project_root=None, asset_root=None,
                 save_dir=None, app_id=None, window_size=None, scale_mode="fit",
                 bar_color=Color.BLACK, theme=None, debug=False, debug_key=Key.F3,
                 persist_preferences=False, locale="en", fallback_locale="en", catalogs=None,
                 physics_interpolation=False, vsync=False, window_icon=None, suspend_on_focus_loss=None):
        self._window = None
        self._closed = False
        self._running = True
        self._paused = False
        self._suspended = False
        self._resume_frame = False
        self.suspend_on_focus_loss = sys.platform == 'android' if suspend_on_focus_loss is None else bool(suspend_on_focus_loss)
        self.time_scale = 1
        self._tasks = {}
        self._android_bridge = None
        self._safe_insets = (0, 0, 0, 0)
        self._edge_touches = set()
        if sys.platform == 'android':
            try:
                import _android_bridge
            except ImportError:
                pass
            else:
                self._android_bridge = _android_bridge
        self._objects = {}
        self._pending = {}
        self._scopes = set()
        self._active_scope = None
        self._transition = None
        self._surface = None
        self.batching = True
        self.culling = True
        self._sprite_batches = WeakKeyDictionary()
        self._mask_passes = WeakKeyDictionary()
        self._screen_notifiers = {}
        self._tilemap_streams = {}
        self._window_size = None
        self.scale_mode = scale_mode
        self.bar_color = bar_color
        self._theme_source = theme
        self._removing = set()
        self._deferred = deque()
        self._dispatching = 0
        self._flushing = False
        self._camera = None
        self._audio_listener = None
        self._audio = None
        self._ui = None
        self._input = Input()
        self._debug = DebugOverlay(self, enabled=debug, key=debug_key)
        self._physics = None
        self._interpolating_step = False
        self._physics_interpolation = bool(physics_interpolation)
        self._lighting = None
        self._canvas_effect = None
        self._world = Canvas()
        self._project_root=Path(project_root or Path.cwd()).resolve()
        self._resources=Resources(self._project_root/Path(asset_root or '.'))
        self._resources._scope_provider = lambda: self._active_scope
        self._resources._sound_evicted = self._sound_evicted
        self.window_icon = (Path(__file__).resolve().parents[1] / 'assets' / 'icon.png'
                            if window_icon is None else self.resources.resolve(window_icon))
        self._app_id=app_id or re.sub(r'[^A-Za-z0-9_.-]+','-',str(title)).strip('.-') or 'doku2d-game'
        # APK updates replace the packaged game tree. Keep saves beside it.
        android_saves = os.environ.get("DOKU2D_ANDROID_SAVE_DIR") if sys.platform == "android" else None
        save_path = self._project_root / Path(save_dir) if save_dir is not None else None
        if android_saves:
            save_path = Path(android_saves) / (Path(save_dir) if save_dir is not None
                                              and not Path(save_dir).is_absolute() else "")
            if not save_path.resolve().is_relative_to(Path(android_saves).resolve()):
                save_path = Path(android_saves)
        self._saves = SaveStore(save_path, app_id=self._app_id)
        self._settings=None
        self._persist_preferences = bool(persist_preferences)
        if self._persist_preferences:
            self.input._restore_preferences(self._preferences('input'),
                                            lambda data: self._remember_preferences('input', data))
            saved_locale = self._preferences('locale')
            if isinstance(saved_locale, str) and saved_locale.strip():
                locale = saved_locale
        self._localization = Localization(self.resources, locale=locale, fallback=fallback_locale)
        for language, path in (catalogs or {}).items():
            self.localization.load_catalog(language, path)
        if self._persist_preferences:
            self.localization.locale_changed.connect(self._save_locale)
        self._services = Services(self)
        self._accumulator = 0.0
        self._clear_color = Color(18, 24, 38)
        self.title = title
        self.size = size
        if window_size is not None:
            self.window_size = window_size
        self.fps_limit = fps_limit
        self.vsync = vsync
        self.physics_fps = physics_fps
        for name, source in (services or {}).items():
            self.services.add(name, source)

    @classmethod
    def from_project(cls,path='doku2d.toml',**overrides):
        from ..config import ProjectConfig
        config=ProjectConfig.load(path)
        return cls(**dict(config.game_options,**overrides))

    @property
    def project_root(self):return self._project_root
    @property
    def app_id(self):return self._app_id
    @property
    def saves(self):return self._saves
    @property
    def settings(self):
        if self._settings is None:
            self._settings = Settings(self.saves, recover=self._persist_preferences)
        return self._settings

    def _preferences(self, section):
        data = self.settings.get('doku2d', {})
        return data.get(section, {}) if isinstance(data, dict) else {}

    def _remember_preferences(self, section, value):
        data = self.settings.get('doku2d', {})
        sections = dict(data) if isinstance(data, dict) else {}
        sections[section] = value
        self.settings['doku2d'] = sections

    def _save_locale(self, locale):
        self._remember_preferences('locale', locale)

    @property
    def localization(self):
        return self._localization

    @property
    def locale(self):
        return self.localization.locale

    @locale.setter
    def locale(self, value):
        self.localization.locale = value

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = str(value)
        if self.window:
            self.window.set_title(self.title)

    @property
    def size(self):
        return Vector2(*self._size)

    @size.setter
    def size(self, value):
        self._size = self._dimensions(value)

    @staticmethod
    def _dimensions(value):
        x, y = Entity._vector(value)
        if x <= 0 or y <= 0 or int(x) != x or int(y) != y:
            raise ValueError("Dimensions must be positive integers")
        return Vector2(int(x), int(y))

    @property
    def window_size(self):
        if self.window is not None:
            return self.window.size
        return Vector2(*(self._window_size or self.size))

    @window_size.setter
    def window_size(self, value):
        self._window_size = self._dimensions(value)
        if self.window is not None:
            self.window.size = self._window_size

    @property
    def scale_mode(self):
        return self._scale_mode

    @scale_mode.setter
    def scale_mode(self, value):
        if value not in ("fit", "integer", "stretch"):
            raise ValueError("scale_mode must be fit, integer or stretch")
        self._scale_mode = value

    def content_rect(self, output_size=None):
        """Presentation rectangle in physical pixels: x, y, width, height."""
        width, height = self.window_size if output_size is None else output_size
        if output_size is None and self._ui is not None:
            keyboard = self._ui._android_keyboard
            if keyboard is not None and keyboard.viewport_height:
                height = min(height, keyboard.viewport_height)
        if width <= 0 or height <= 0:
            return (0, 0, 0, 0)
        if self.scale_mode == "stretch":
            return (0, 0, width, height)
        scale = min(width / self.size.x, height / self.size.y)
        if self.scale_mode == "integer" and scale >= 1:
            scale = int(scale)
            w, h = self.size.x * scale, self.size.y * scale
            return ((width - w) // 2, (height - h) // 2, w, h)
        w, h = self.size.x * scale, self.size.y * scale
        return ((width - w) / 2, (height - h) / 2, w, h)

    @property
    def safe_area(self):
        """Logical x, y, width and height clear of Android system edges."""
        left, top, right, bottom = self._safe_insets
        if not any(self._safe_insets):
            return 0, 0, self.size.x, self.size.y
        x, y, width, height = self.content_rect()
        if not width or not height:
            return 0, 0, 0, 0
        physical_w, physical_h = self.window_size
        x0 = min(width, max(0, left-x))*self.size.x/width
        y0 = min(height, max(0, top-y))*self.size.y/height
        x1 = min(width, max(0, physical_w-right-x))*self.size.x/width
        y1 = min(height, max(0, physical_h-bottom-y))*self.size.y/height
        return x0, y0, max(0,x1-x0), max(0,y1-y0)

    def _poll_activity(self):
        bridge = self._android_bridge
        if bridge is None:
            return
        if hasattr(bridge, 'safe_insets'):
            self._safe_insets = bridge.safe_insets()
        if self.suspend_on_focus_loss and hasattr(bridge, 'game_foreground'):
            self._suspend(not bridge.game_foreground())

    def _system_touch(self, event):
        if event.type == Event.TOUCH_BEGAN and any(self._safe_insets):
            left, top, right, bottom = self._safe_insets
            w, h = self.window_size
            x, y = event.position
            if not (left <= x < w-right and top <= y < h-bottom):
                self._edge_touches.add(event.finger)
        if event.finger not in self._edge_touches:
            return False
        if event.type == Event.TOUCH_ENDED:
            self._edge_touches.discard(event.finger)
        return True

    def window_to_screen(self, point, *, output_size=None, allow_outside=False):
        """Convert a physical window pixel to logical screen coordinates."""
        px, py = Entity._vector(point)
        x, y, w, h = self.content_rect(output_size)
        if not w or not h or (not allow_outside and not (x <= px < x+w and y <= py < y+h)):
            return None
        return Vector2((px-x)*self.size.x/w, (py-y)*self.size.y/h)

    def screen_to_window(self, point, *, output_size=None):
        px, py = Entity._vector(point)
        x, y, w, h = self.content_rect(output_size)
        return Vector2(x+px*w/self.size.x, y+py*h/self.size.y)

    def screen_to_world(self, point, canvas=None):
        x, y = Entity._vector(point)
        view = self.make_view(canvas or self.world)
        return view.transform.inverse.transform_point((2*x/self.size.x-1, 1-2*y/self.size.y))

    def world_to_screen(self, point, canvas=None):
        view = self.make_view(canvas or self.world)
        x, y = view.transform.transform_point(Entity._vector(point))
        return Vector2((x+1)*self.size.x/2, (1-y)*self.size.y/2)

    def window_to_world(self, point, canvas=None, *, output_size=None):
        screen = self.window_to_screen(point, output_size=output_size)
        return None if screen is None else self.screen_to_world(screen, canvas)

    def world_to_window(self, point, canvas=None, *, output_size=None):
        return self.screen_to_window(self.world_to_screen(point, canvas), output_size=output_size)

    @property
    def window(self):
        return self._window

    @property
    def objects(self):
        return tuple(self._objects)

    @property
    def world(self):
        return self._world

    @property
    def services(self):
        return self._services

    @property
    def resources(self):
        return self._resources

    @property
    def closed(self):
        return self._closed

    @property
    def running(self):
        return self._running

    @property
    def paused(self):
        return self._paused

    @paused.setter
    def paused(self, value):
        value = bool(value)
        if self._paused != value and self._physics_interpolation and self._physics is not None:
            self._physics._reset_interpolation()
        self._paused = value

    @property
    def physics_interpolation(self):
        """Draw moving physics bodies between their last two fixed poses."""
        return self._physics_interpolation

    @physics_interpolation.setter
    def physics_interpolation(self, value):
        value = bool(value)
        if value != self._physics_interpolation and self._physics is not None:
            self._physics._reset_interpolation()
        self._physics_interpolation = value

    @property
    def _physics_blend(self):
        return min(1.0, self._accumulator * self.physics_fps)

    @property
    def camera(self):
        return self._camera

    @camera.setter
    def camera(self, value):
        if value is not None and value.game is not self:
            raise ValueError("Camera must be registered with this game")
        self._camera = value

    @property
    def audio_listener(self):
        return self._audio_listener

    @audio_listener.setter
    def audio_listener(self, value):
        if value is not None and value.game is not self:
            raise ValueError("Listener must be registered with this game")
        self._audio_listener = value

    @property
    def input(self):
        return self._input

    @property
    def audio(self):
        if self._audio is None:
            from ..audio.mixer import AudioMixer
            if self._persist_preferences:
                self._audio = AudioMixer(self, preferences=self._preferences('audio'),
                                         save=lambda data: self._remember_preferences('audio', data))
            else:
                self._audio = AudioMixer(self)
        return self._audio

    @property
    def debug(self):
        return self._debug

    @property
    def physics(self):
        if self._physics is None:
            from ..physics.world import PhysicsWorld
            self._physics = PhysicsWorld(self)
        return self._physics

    @property
    def ui(self):
        from ..gui.runtime import UI
        if self._ui is None:
            self._ui = UI(self)
        return self._ui

    @property
    def fps_limit(self):
        return self._fps_limit

    @fps_limit.setter
    def fps_limit(self, value):
        if not isfinite(value) or int(value) != value or value < 0:
            raise ValueError("fps_limit must be a nonnegative integer")
        self._fps_limit = int(value)
        if self.window is not None and not self.vsync:
            self.window.set_framerate_limit(self._fps_limit)

    @property
    def vsync(self):
        """Synchronize frame presentation with the display's refresh cycle."""
        return self._vsync

    @vsync.setter
    def vsync(self, value):
        self._vsync = bool(value)
        if self.window is not None:
            self._apply_frame_pacing()

    def _apply_frame_pacing(self):
        # SFML's software limiter and vertical synchronization must run separately.
        if self.vsync:
            self.window.set_framerate_limit(0)
            self.window.set_vertical_synchronization_enabled(True)
        else:
            self.window.set_vertical_synchronization_enabled(False)
            self.window.set_framerate_limit(self.fps_limit)

    @property
    def physics_fps(self):
        return self._physics_fps

    @physics_fps.setter
    def physics_fps(self, value):
        if not isfinite(value) or value <= 0:
            raise ValueError("physics_fps must be positive and finite")
        self._physics_fps = float(value)

    @property
    def clear_color(self):
        return self._clear_color

    @clear_color.setter
    def clear_color(self, value):
        self._clear_color = value if isinstance(value, Color) else Color(*value)

    def create_tween(self,*,owner=None):
        from ..animation.tween import Tween
        if owner is not None and (owner.game or owner._pending_game) is not self:raise ValueError('Tween owner must belong to this game')
        return self.add(Tween(owner=owner), scope=owner.scope if owner else None)

    def create_scope(self):
        return EntityScope(self)

    @property
    def time_scale(self):
        """Speed of simulation and world objects. Screen-space updates use real time."""
        return self._time_scale

    @time_scale.setter
    def time_scale(self, value):
        if not isfinite(value) or value < 0:
            raise ValueError('Time scale must be finite and nonnegative')
        self._time_scale = float(value)

    @property
    def suspended(self):
        return self._suspended

    def _suspend(self, value):
        if self.suspended == value:
            return
        self._suspended = value
        self._accumulator = 0.0
        self._resume_frame = not value
        self.input.clear()
        self._edge_touches.clear()
        for obj in self.objects:
            if getattr(obj, '_is_audio_player', False):
                obj._audio_update(suspended=value or not obj.can_process())
        (self.suspending if value else self.resumed).emit()

    def spawn(self, coroutine, *, scope=None):
        """Schedule an async gameplay function on the main loop."""
        from .tasks import GameTask

        scope = scope or self._active_scope
        task = GameTask(self, coroutine, scope)
        if self.closed or scope is not None and (scope.closed or scope.game is not self):
            task.cancel()
            raise ValueError('A task needs a running game and open local scope')
        self._tasks[task] = None
        return task

    def wait(self, seconds=0, *, unscaled=False):
        """Wait at least one frame, optionally using elapsed real time."""
        from .tasks import _Wait

        return _Wait(seconds=seconds, unscaled=unscaled)

    def wait_signal(self, signal):
        """Wait for a Signal and return its positional and keyword arguments."""
        from .tasks import _Wait

        if not isinstance(signal, Signal):
            raise TypeError('Expected a Signal')
        return _Wait(signal=signal)

    def transition(self, build, *, old_scope=None, preload=(), prepare=None,
                   fade_out=.25, fade_in=.25, loading_text='Loading'):
        """Fade out, prepare assets, build a new scope, and fade back in."""
        from .transition import Transition
        if self._transition is not None:
            raise RuntimeError('A transition is already active')
        if old_scope is not None and (old_scope.game is not self or old_scope.closed):
            raise ValueError('Old scope must be open and belong to this game')
        if isinstance(preload, (str, Path)):
            preload = (preload,)
        transition = Transition(build, old_scope=old_scope, preload=tuple(preload), prepare=prepare,
                                fade_out=fade_out, fade_in=fade_in, loading_text=loading_text)
        self._transition = transition
        try:
            return self.add(transition, persistent=True)
        except Exception:
            self._transition = None
            raise

    @contextmanager
    def _using_scope(self, scope):
        previous, self._active_scope = self._active_scope, scope
        try:
            yield
        finally:
            self._active_scope = previous

    def _sound_evicted(self, sound):
        if self._audio is not None:
            self._audio._discard_effects(sound)

    def add(self, source, *, canvas=None, persistent=False, scope=None):
        if self.closed:
            raise RuntimeError("Game is closed")
        entity = instantiate(source)
        if not isinstance(entity, Entity):
            raise TypeError("Game.add expects an Entity, class or factory")
        if entity.game is not None or getattr(entity, "_pending_game", None) is not None:
            raise ValueError("Object is already registered or waiting to be added")
        scope = None if persistent else (scope or self._active_scope)
        if scope is not None and (scope.game is not self or scope.closed):
            raise ValueError("Scope must be open and belong to this game")
        if canvas is not None:
            entity.canvas = canvas
        entity._scope = scope
        if scope is not None:
            scope._members[entity] = None
        pending = (bool(persistent),)
        self._pending[entity] = pending
        entity._pending_game = self
        self._schedule(self._add_now, entity, pending)
        if not self._dispatching:
            self.flush_deferred()
        return entity

    def _forget_scope(self, entity):
        if entity._scope is not None:
            entity._scope._members.pop(entity, None)
            entity._scope = None

    def _discard_pending(self, entity):
        del self._pending[entity]
        entity._pending_game = None
        self.services._forget(entity)
        self._forget_scope(entity)
        if self._transition is entity:
            self._transition = None

    def _add_now(self, entity, pending):
        # A cancelled callback must not register a newer addition of the same entity.
        if self._pending.get(entity) is pending:
            with self._using_scope(entity._scope):
                self._register_now(entity, pending[0])

    def _register_now(self, entity, persistent):
        if entity not in self._pending:
            return
        del self._pending[entity]
        entity._pending_game = None
        self._objects[entity] = persistent
        entity._game = self
        self._dispatching += 1
        pending_before = set(self._pending)
        try:
            if hasattr(entity,'_bind_resources'):entity._bind_resources(self.resources)
            if getattr(entity, "_is_physics_body", False):
                self.physics.add(entity)
            entity.on_added()
            entity.added.emit()
            if not entity._ready_called:
                entity.on_ready()
                entity._ready_called = True
                entity.ready.emit()
            self.object_added.emit(entity)
        except Exception:
            for pending in set(self._pending) - pending_before:
                self._discard_pending(pending)
            self._remove_now(entity)
            raise
        finally:
            self._dispatching -= 1

    def remove(self, entity):
        if entity in self._pending:
            self._discard_pending(entity)
            if getattr(entity,'_is_canvas_group',False):
                for member in entity.members:
                    if member.game is self or member._pending_game is self:self.remove(member)
            return
        if entity.game is not self:
            raise ValueError("Object is not registered with this game")
        if entity not in self._removing:
            self._removing.add(entity)
            self._schedule(self._remove_now, entity)
        if not self._dispatching:
            self.flush_deferred()

    def _remove_now(self, entity):
        if entity not in self._objects:
            return
        self._dispatching += 1
        try:
            entity.on_removed()
            entity.removed.emit()
        finally:
            if self._physics is not None and getattr(entity, "_is_physics_body", False):
                self.physics.remove(entity)
            self.input.release_source(entity)
            if not self.closed:
                for obj in self.objects:
                    if getattr(obj,'_tween_owner',None) is entity:obj.kill()
            self._objects.pop(entity, None)
            self._removing.discard(entity)
            self.services._forget(entity)
            if self.camera is entity:
                self._camera = None
            if self.audio_listener is entity:
                self._audio_listener = None
            group=entity._canvas_group
            if group is not None and group.game is self and group not in self._removing:group._forget(entity)
            entity._game = None
            self._forget_scope(entity)
            self._dispatching -= 1
        self.object_removed.emit(entity)

    def replace(self, *sources):
        """Replace temporary content; persistent objects and services survive."""
        entities = [instantiate(source) for source in sources]
        if len(set(map(id, entities))) != len(entities):
            raise ValueError("An object cannot be supplied twice")
        for entity in entities:
            if not isinstance(entity, Entity) or entity.game or getattr(entity, "_pending_game", None):
                raise ValueError("Replacement objects must be unregistered Entities")
        if self.closed:
            raise RuntimeError("Game is closed")
        for entity in entities:
            self._pending[entity] = (False,)
            entity._pending_game = self
        self._schedule(self._replace_now, entities)
        if not self._dispatching:
            self.flush_deferred()

    def _replace_now(self, entities):
        outgoing_scopes = tuple(self._scopes)
        previous = [(obj, obj.canvas, obj.scope) for obj, persistent in self._objects.items() if not persistent]
        # Content queued by the outgoing objects must not leak into the new set.
        for obj, (persistent,) in tuple(self._pending.items()):
            if not persistent and obj not in entities:
                self._discard_pending(obj)
        self._dispatching += 1
        try:
            for obj, _, _ in reversed(previous):
                self._remove_now(obj)
            pending_before = set(self._pending)
            try:
                for entity in entities:
                    if entity in self._pending:
                        self._add_now(entity, self._pending[entity])
            except Exception:
                for entity in entities:
                    if entity.game is self:
                        self._remove_now(entity)
                    if entity in self._pending:
                        self._discard_pending(entity)
                for pending in set(self._pending) - pending_before:
                    self._discard_pending(pending)
                for obj, canvas, scope in previous:
                    obj.canvas = canvas
                    if scope is not None and not scope.closed:
                        obj._scope = scope
                        scope._members[obj] = None
                    self._pending[obj] = (False,)
                    obj._pending_game = self
                    self._add_now(obj, self._pending[obj])
                raise
            for scope in outgoing_scopes:
                scope.close()
        finally:
            self._dispatching -= 1

    def call_deferred(self, callback, *args, **kwargs):
        scope = self._active_scope
        if scope is None:
            self._schedule(callback, *args, **kwargs)
        elif not scope.closed:
            self._schedule(scope._invoke, callback, *args, **kwargs)

    def _schedule(self, callback, *args, **kwargs):
        if self.closed:
            raise RuntimeError("Game is closed")
        self._deferred.append((callback, args, kwargs))

    def flush_deferred(self):
        if self._dispatching or self._flushing:
            return
        self._flushing = True
        try:
            # Newly queued work waits for the next boundary, preventing recursive loops.
            for _ in range(len(self._deferred)):
                callback, args, kwargs = self._deferred.popleft()
                callback(*args, **kwargs)
        finally:
            self._flushing = False

    def _process(self, method, dt, signal, unscaled_dt=None):
        default = getattr(Entity, method)
        frame_update = method == "update"
        self._dispatching += 1
        try:
            signal.emit(dt)
            for obj in self.objects:
                cls = type(obj)
                has_advance = frame_update and (cls._advance is not Entity._advance or '_advance' in obj.__dict__)
                has_update = getattr(cls, method) is not default or method in obj.__dict__
                if not (has_advance or has_update) or obj.game is not self or obj in self._removing or not obj.can_process():
                    continue
                real_time = unscaled_dt is not None and (getattr(obj, '_is_control', False)
                                                        or obj.canvas is not None and obj.canvas.screen_space)
                elapsed = unscaled_dt if real_time else dt
                if not real_time and not elapsed and unscaled_dt and not self.time_scale:
                    continue
                if obj.scope is self._active_scope:
                    if has_advance:
                        obj._advance(elapsed)
                    getattr(obj, method)(elapsed)
                else:
                    with self._using_scope(obj.scope):
                        if has_advance:
                            obj._advance(elapsed)
                        getattr(obj, method)(elapsed)
        finally:
            self._dispatching -= 1
            self.flush_deferred()

    def update(self, dt):
        if self.closed:
            raise RuntimeError("Game is closed")
        if not isfinite(dt) or dt < 0:
            raise ValueError("Delta time must be finite and nonnegative")
        if self.suspended:
            return
        if self._resume_frame:
            dt = 0
            self._resume_frame = False
        self.input._gestures.update()
        self.input._update_vibrations()
        if self.resources._pending_preloads:
            with self.debug._measure('streaming'):
                self.resources.update_preloads()
        self.flush_deferred()
        if self._transition is not None and self._transition.game is self:
            self._transition._step(min(dt, .25))
        self._refresh_screen_notifiers()
        if self._ui:
            self._ui.arrange()
            self._ui._update_android_keyboard()
        self.input.set_gui_captured(self._ui is not None and self._ui.keyboard_captured)
        if self.debug.enabled:
            self.debug._sample(dt)
        dt = min(dt,0.25)
        step = 1/self.physics_fps
        world_dt = min(dt * self.time_scale, .25)
        self._accumulator += world_dt
        try:
            steps = int((self._accumulator+step*1e-9)/step)
            if steps:
                with self.debug._measure('physics'):
                    for _ in range(steps):
                        if not self.running:
                            break
                        self._fixed_update(step)
                        self._accumulator = max(0, self._accumulator-step)
            if self.running:
                with self.debug._measure('update'):
                    self._process("update", world_dt, self.updated, dt)
                    for task in tuple(self._tasks):
                        task._step(0 if self.paused else world_dt, dt)
                    # Resolve followers after gameplay, independently of registration order.
                    for obj in self.objects:
                        if hasattr(obj, "_camera_update") and obj.can_process():
                            obj._camera_update(world_dt)
                    if self._tilemap_streams:
                        with self.debug._measure('streaming'):
                            for stream in tuple(self._tilemap_streams):
                                if stream.cover_view and stream.can_process():
                                    stream._cover_camera()
                    for obj in self.objects:
                        if hasattr(obj, "_listener_update") and obj.can_process():
                            obj._listener_update()
                    if self._audio is not None:
                        self._audio._update_ducking(dt)
                        self._audio._update_reverb(dt)
                    for obj in self.objects:
                        if getattr(obj, "_is_audio_player", False):
                            obj._audio_update(suspended=not obj.can_process())
        finally:
            self.input._gestures.end_frame()
            self.input._end_frame()

    def _fixed_update(self, step):
        self.input._begin_physics()
        self._interpolating_step = self.physics_interpolation and not self.paused
        try:
            if self._interpolating_step and self._physics is not None:
                self._physics._capture_poses()
            self._process("physics_update", step, self.physics_updated)
            if self._tilemap_streams:
                with self.debug._measure('streaming'):
                    for stream in tuple(self._tilemap_streams):
                        if stream.can_process():
                            stream.refresh()
            for obj in self.objects:
                if hasattr(obj, "_sync_collisions"):
                    obj._sync_collisions()
            self.flush_deferred()
            if self._physics is not None and not self.paused:
                self._dispatching += 1
                try:
                    self.physics.step(step)
                finally:
                    self._dispatching -= 1
                self.flush_deferred()
        finally:
            self._interpolating_step = False
            self.input._end_physics()

    def draw_list(self):
        # A Canvas is one composited surface; equal orders keep registration order.
        indices = {}
        visible = []
        for obj in self._objects:
            if getattr(obj, '_is_screen_notifier', False):
                continue
            canvas = obj.canvas or self.world
            order = indices.setdefault(canvas, len(indices))
            if obj.visible and obj not in self._removing:
                depth = obj.render_position.y + obj.y_sort_offset if canvas.y_sort else 0
                visible.append(((canvas.order, order, obj.z_index, depth), obj))
        visible.sort(key=lambda item: item[0])
        return [obj for _, obj in visible]

    def _refresh_screen_notifiers(self):
        if not self._screen_notifiers:
            return
        views = {}
        self._dispatching += 1
        try:
            with self.debug._measure('update'):
                changes = []
                for notifier in tuple(self._screen_notifiers):
                    if notifier not in self._removing:
                        signal = notifier._update_visibility(views)
                        if signal is not None:
                            changes.append((notifier, signal))
                for notifier, signal in changes:
                    if notifier not in self._removing:
                        with self._using_scope(notifier.scope):
                            signal.emit()
        finally:
            self._dispatching -= 1
            self.flush_deferred()

    @staticmethod
    def _pixel_view(size):
        # SFML's default window view retains the dimensions from window creation.
        return View(Rect((0, 0), size))

    def make_view(self, canvas):
        view = self._pixel_view(self.size)
        camera = self.camera
        if not canvas.screen_space and camera is not None and camera.enabled:
            displacement = camera.screen_center - self.size / 2
            view.center = (self.size.x / 2 + displacement.x * canvas.parallax.x,
                           self.size.y / 2 + displacement.y * canvas.parallax.y)
            view.size = (self.size.x / camera.zoom.x, self.size.y / camera.zoom.y)
            view.rotation = camera.view_rotation
            if canvas.pixel_snap and not view.rotation.radians:
                # Align the view's origin once so every tile and light shares a grid.
                half_w, half_h = view.size / 2
                x, y = view.center
                sx, sy = self.size.x / (2 * half_w), self.size.y / (2 * half_h)
                view.center = (half_w + floor((x - half_w) * sx + .5) / sx,
                               half_h + floor((y - half_h) * sy + .5) / sy)
        return view

    def _draw_canvas_objects(self, target, objects, canvas, *, batch_owner=None, view=None):
        from ..rendering.batching import SpriteBatch, sprite_source, supports_pose
        from ..rendering.culling import ViewCuller, affine, pose

        view_override = view is not None
        view = self.make_view(canvas) if view is None else view
        snap = None
        if canvas.pixel_snap and not view.rotation.radians:
            left, top = view.center - view.size / 2
            sx, sy = target.size.x / view.size.x, target.size.y / view.size.y

            def snap(point):
                x, y = point
                return (left + floor((x - left) * sx + .5) / sx,
                        top + floor((y - top) * sy + .5) / sy)

        batch = None
        known_pose = batch_owner is None or supports_pose(batch_owner)
        culler = ViewCuller(view) if self.culling and known_pose else None
        group = affine(pose(batch_owner)) if culler is not None and batch_owner is not None else None
        snap_batch = snap is not None and batch_owner is None
        if self.batching and known_pose and (not canvas.pixel_snap or snap_batch) and not view_override:
            owner = canvas if batch_owner is None else batch_owner
            batch = self._sprite_batches.get(owner)
            if batch is None:
                batch = self._sprite_batches[owner] = SpriteBatch()
            batch.begin(target, view, owner, snapped=snap_batch)
        try:
            for obj in objects:
                if getattr(obj, '_is_light', False) or getattr(obj, '_is_occluder', False) or getattr(obj, '_is_canvas_modulate', False):
                    continue
                sprite = sprite_source(obj) if batch is not None or culler is not None else None
                if sprite is not None:
                    position, quad = pose(obj), sprite._batch_quad()
                    if snap is not None:
                        position = (snap(position[0]), position[1], position[2])
                    if culler is not None and obj.cullable and not culler.sprite(quad, position, group):
                        continue
                    if batch is not None and obj.batchable:
                        batch.add(obj, sprite, position, quad)
                        continue
                if batch is not None:
                    batch.flush()
                target.view = view
                shader = obj.material._resolve(self.resources) if obj.material is not None else None
                transform = obj.render_transform
                if canvas.pixel_snap:
                    origin = transform.transform_point((0,0))
                    if snap is None:
                        ndc = view.transform.transform_point(origin)
                        size = target.size
                        snapped = target.map_pixel_to_coords((floor((ndc.x+1)*size.x/2 + .5),
                                                              floor((1-ndc.y)*size.y/2 + .5)), view)
                    else:
                        snapped = snap(origin)
                    if tuple(origin) != tuple(snapped):
                        adjustment = Transform()
                        adjustment.translate(Vector2(*snapped) - origin)
                        adjustment.combine(transform)
                        transform = adjustment
                states = RenderStates(transform=transform, shader=shader)
                if obj.mask is None:
                    self._draw_entity(obj, target, states)
                else:
                    from ..rendering.mask import _MaskPass

                    effect = self._mask_passes.get(obj)
                    if effect is None:
                        effect = self._mask_passes[obj] = _MaskPass(self)
                    with self._using_scope(obj.scope):
                        effect.render(target, obj.mask, transform, lambda surface: self._draw_entity(obj, surface, states))
            if batch is not None:
                batch.flush()
        finally:
            if batch is not None:
                batch.end()

    def _draw_entity(self, obj, target, states):
        if getattr(obj, '_is_control', False) and self._ui:
            self._ui.draw(obj, target, states)
        else:
            obj.render(target, states)

    def create_render_texture(self, size=None):
        """Create an SFML render texture included in this game's debug draw count."""
        from ..rendering.targets import MeasuredTexture
        target = MeasuredTexture(*(self.size if size is None else self._dimensions(size)))
        target._debug = self.debug
        return target

    def render(self, target):
        self.debug._working_draw_calls = 0
        self.debug._counting_draws = self.debug.enabled
        try:
            with self.debug._measure('render'):
                self._render_frame(target)
        finally:
            self.debug._counting_draws = False
        self.debug._last_draw_calls = self.debug._working_draw_calls
        if self.window is None:
            self.debug._publish_profile()

    def _render_frame(self, target):
        output_size = target.size
        x, y, w, h = self.content_rect(None if target is self.window else output_size)
        if tuple(output_size) == tuple(self.size) and (x, y, w, h) == (0, 0, *self.size):
            self._render_content(target)
            return
        if not w or not h:
            return
        if self._surface is None or tuple(self._surface.size) != tuple(self.size):
            self._surface = self.create_render_texture()
        surface = self._surface
        surface.reset_GL_states()
        surface.clear(self.clear_color)
        self._render_content(surface)
        surface.display()
        sprite = Sprite(surface.texture)
        sprite.position = (x, y)
        sprite.scale = (w/self.size.x, h/self.size.y)
        original = target.view
        target.reset_GL_states()
        target.view = self._pixel_view(output_size)
        try:
            target.clear(self.bar_color)
            target.draw(sprite)
        finally:
            target.view = original

    def _render_content(self, target):
        self.flush_deferred()
        original_view=target.view
        self._dispatching+=1
        try:
            if self._ui:self._ui.arrange()
            groups={}
            visible = self.draw_list()
            if self.debug.visible:
                self.debug._begin_frame()
            for obj in visible:
                if obj._canvas_group is None:groups.setdefault(obj.canvas or self.world,[]).append(obj)
            added_canvas = False
            for canvas in (self.world, self._ui.canvas if self._ui is not None else None):
                if canvas is not None and canvas.material is not None and canvas not in groups:
                    groups[canvas] = []
                    added_canvas = True
            layers = sorted(groups.items(), key=lambda pair: pair[0].order) if added_canvas else groups.items()
            for canvas, objects in layers:
                if canvas.material is None:
                    self._draw_layer(target, canvas, objects)
                else:
                    if self._canvas_effect is None:
                        from ..rendering.shader import CanvasEffect
                        self._canvas_effect = CanvasEffect(self)
                    self._canvas_effect.render(target, canvas.material,
                                               lambda surface: self._draw_layer(surface, canvas, objects))
            if self._ui:self._ui.draw_popup(target)
            if self.debug.visible:
                counting = self.debug._counting_draws
                self.debug._counting_draws = False
                try:
                    self.debug._draw(target, len(visible))
                finally:
                    self.debug._counting_draws = counting and self.debug.enabled
        finally:
            target.view=original_view
            self._dispatching-=1
            self.flush_deferred()

    def _draw_layer(self, target, canvas, objects):
        tint = canvas.ambient
        lit = canvas.lighting and ((tint.r, tint.g, tint.b, tint.a) != (255, 255, 255, 255) or any(
            (getattr(obj, '_is_canvas_modulate', False) or getattr(obj, '_is_light', False)) and obj.enabled
            for obj in objects))
        if lit:
            if self._lighting is None:
                from ..rendering.lighting import LightingRenderer
                self._lighting = LightingRenderer(self)
            self._lighting.render(target, canvas, objects, self._draw_canvas_objects)
        else:
            self._draw_canvas_objects(target, objects, canvas)

    def handle_event(self, event):
        self._dispatching += 1
        try:
            kind = getattr(event, 'type', None)
            activity = self._android_bridge is not None and hasattr(self._android_bridge, 'game_foreground')
            if kind == Event.LOST_FOCUS:
                self._edge_touches.clear()
            if kind == Event.LOST_FOCUS and self.suspend_on_focus_loss and not activity:
                self._suspend(True)
            elif kind == Event.GAINED_FOCUS and self.suspended and not activity:
                self._suspend(False)
            touch = kind in (Event.TOUCH_BEGAN, Event.TOUCH_MOVED, Event.TOUCH_ENDED)
            if touch and self._system_touch(event):
                return True
            self.input._note_device(event)
            if self.input._consume_capture_event(event):
                if event.type == Event.KEY_RELEASED:
                    self.debug._event(event)
                return True
            if self.debug._event(event):
                self.input._handle_event(event, consumed=True)
                return True
            consumed = self._ui is not None and self._ui.handle_event(event)
            if touch and self.input._gestures.event(event, self.window_to_screen(event.position), consumed=consumed):
                consumed = True
            self.input.set_gui_captured(self._ui is not None and self._ui.keyboard_captured)
            self.input._handle_event(event,consumed=consumed)
            if consumed:
                return True
            for obj in reversed(self.draw_list()):
                if getattr(obj, "_is_control", False):
                    continue
                if obj not in self._removing and obj.can_process():
                    with self._using_scope(obj.scope):
                        if obj.handle_event(event):
                            return True
            return False
        finally:
            self._dispatching -= 1
            self.flush_deferred()

    def quit(self):
        self._running = False

    def close(self):
        if self.closed:
            return
        self._closed = True
        self.quit()
        for task in tuple(self._tasks):
            task.cancel()
        for scope in tuple(self._scopes):
            scope._disconnect()
        self._scopes.clear()
        for obj in tuple(self._pending):
            self._discard_pending(obj)
        self._deferred.clear()
        errors = []
        # Persistent services remain available during temporary objects' cleanup.
        ordered = sorted(self.objects, key=lambda obj: self._objects[obj])
        for obj in ordered:
            try:
                self._remove_now(obj)
            except Exception as error:
                errors.append(error)
        self.services._objects.clear()
        self.input.clear()
        if self._settings is not None:
            try:self._settings.flush()
            except Exception as error:errors.append(error)
        self.resources.clear()
        self._lighting=None
        self._canvas_effect = None
        self._surface=None
        self._sprite_batches.clear()
        if errors:
            raise errors[0]

    def run(self, *objects, max_frames=None):
        if self.window is not None or self.closed or not self.running:
            raise RuntimeError("Create a new Game before starting another run")
        if max_frames is not None and (int(max_frames) != max_frames or max_frames < 0):
            raise ValueError("max_frames must be a nonnegative integer")
        from ..rendering.targets import MeasuredWindow
        self._window = MeasuredWindow(VideoMode(*self.window_size), self.title)
        self._window._debug = self.debug
        try:
            # Android gets its launcher icon directly from the APK resources.
            if sys.platform != "android":
                icon = self.resources._native_asset(Image, self.resources.resolve(self.window_icon))
                self.window.set_icon(int(icon.width), int(icon.height), bytes(icon.pixels))
            self._apply_frame_pacing()
            for obj in objects:
                self.add(obj)
            clock, frames = Clock(), 0
            while self.window.is_open and self.running:
                if max_frames is not None and frames >= max_frames:
                    break
                frame_started = perf_counter() if self.debug.enabled and self.debug.show_profile else None
                with self.debug._measure('events'):
                    self._poll_activity()
                    for event in self.window.events:
                        if event.type == Event.CLOSED:
                            self.quit()
                        self.handle_event(event)
                if not self.running:
                    break
                dt = clock.restart().seconds
                if self.suspended:
                    sleep(.01)
                    continue
                self.update(dt)
                if not self.running:
                    break
                self.window.clear(self.clear_color)
                self.render(self.window)
                with self.debug._measure('present'):
                    self.window.display()
                frame_ms = (perf_counter() - frame_started) * 1000 if frame_started is not None else None
                self.debug._publish_profile(frame_ms)
                frames += 1
        finally:
            try:
                self.close()
            finally:
                self.window.close()
                self._window = None
