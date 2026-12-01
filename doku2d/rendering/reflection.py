"""Flat horizontal reflections of selected world canvases."""

from math import isfinite

from sfml.graphics import BLEND_NONE, Color, Shader

from ..core.canvas import Canvas
from ..core.entity import Entity
from .mask import PolygonMask, _MaskPass
from .shader import draw_effect, draw_tinted_texture


_WAVE = b'''
uniform sampler2D source;
uniform float phase;
uniform float strength;
void main() {
    vec2 uv = gl_TexCoord[0].xy;
    uv.x += sin(uv.y * 73.0 + phase) * strength;
    gl_FragColor = texture2D(source, uv);
}
'''


class ReflectionSurface(Entity):
    def __init__(self, *, rect, sources, opacity=0.35, wave_strength=0):
        super().__init__()
        x, y, width, height = rect
        sources = tuple(sources)
        if not sources or any(not isinstance(canvas, Canvas) or canvas.screen_space for canvas in sources):
            raise ValueError('Reflection sources must be world canvases')
        if any(not isfinite(value) for value in rect) or width <= 0 or height <= 0:
            raise ValueError('Reflection rectangle must have a positive finite size')
        if not isfinite(opacity) or not 0 <= opacity <= 1 or not isfinite(wave_strength) or wave_strength < 0:
            raise ValueError('Invalid reflection opacity or wave strength')
        self.position = x, y
        self._sources, self._opacity, self._wave = sources, opacity, wave_strength
        self._phase = 0.0
        self._clip = PolygonMask([(0,0),(width,0),(width,height),(0,height)])
        self._capture = self._mask_pass = self._shader = None

    def _advance(self, dt):
        self._phase = (self._phase + 4*dt) % 6.283185307

    def render(self, target, states):
        game = self.game
        if not self._opacity:
            return
        if self._capture is None or tuple(self._capture.size) != tuple(target.size):
            self._capture = game.create_render_texture(target.size)
        if self._mask_pass is None:
            self._mask_pass = _MaskPass(game)
        capture = self._capture
        capture.reset_GL_states()
        capture.clear(Color.TRANSPARENT)
        objects = [obj for obj in game.draw_list()
                   if not isinstance(obj, ReflectionSurface) and obj._canvas_group is None]
        waterline = states.transform.transform_point((0,0)).y
        for canvas in self._sources:
            view = game.make_view(canvas)
            view.center = view.center.x, 2*waterline-view.center.y
            view.rotation = -view.rotation.degrees
            view.size = view.size.x, -view.size.y
            game._draw_canvas_objects(capture, (obj for obj in objects if (obj.canvas or game.world) is canvas),
                                      canvas, view=view)
        capture.display()
        if self._wave and self._shader is None and Shader.is_available():
            self._shader = Shader.from_memory(fragment=_WAVE)

        def draw(surface):
            if self._shader is not None:
                self._shader.set_uniform('source', capture.texture)
                self._shader.set_uniform('phase', self._phase)
                self._shader.set_uniform('strength', self._wave / capture.size.x)
                draw_effect(game, surface, capture.texture, self._shader, blend_mode=BLEND_NONE)
            else:
                draw_tinted_texture(game, surface, capture.texture, Color.WHITE)

        self._mask_pass.render(target, self._clip, states.transform, draw, opacity=self._opacity)

    def on_removed(self):
        self._capture = self._mask_pass = self._shader = None
