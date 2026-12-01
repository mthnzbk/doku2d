"""Per-game resource cache with one path policy and copyable map data."""
from concurrent.futures import CancelledError, Future, ThreadPoolExecutor
from pathlib import Path
from copy import deepcopy
import json
from sfml.graphics import Texture,Font,Image,Color
from sfml.audio import SoundBuffer
from .entity import Object
from .asset_pack import AssetPack, MARKER


_ASSET_TYPES = {
    '.png': 'textures', '.jpg': 'textures', '.jpeg': 'textures', '.bmp': 'textures',
    '.ttf': 'fonts', '.otf': 'fonts',
    '.wav': 'sounds', '.ogg': 'sounds', '.flac': 'sounds',
    '.tmx': 'maps', '.tmj': 'maps', '.json': 'json',
}


class PreloadRequest:
    """Status of a set of assets requested with Resources.preload_async."""

    def __init__(self, assets):
        self._assets = assets

    @property
    def done(self):
        return all(asset.done() for asset in self._assets.values())

    @property
    def progress(self):
        """Fraction of assets finished, including failed or cancelled assets."""
        return (sum(asset.done() for asset in self._assets.values()) / len(self._assets)
                if self._assets else 1.0)

    @property
    def errors(self):
        errors = {}
        for path, asset in self._assets.items():
            if asset.cancelled():
                errors[path] = CancelledError()
            elif asset.done() and (error := asset.exception()) is not None:
                errors[path] = error
        return errors


# PySFML keeps the font's buffer pointer for lazy glyph loading and its Font
# type does not support weak references. Retain each distinct buffer.
_FONT_BUFFERS = {}


class Resources(Object):
    def __init__(self,root='.'):
        super().__init__()
        self._root=Path(root).resolve()
        self._pack = AssetPack(self._root) if (self._root / MARKER).is_file() else None
        self._textures={};self._fonts={};self._sounds={};self._maps={};self._json={};self._text={}
        self._atlases = {}
        self._preloader = None
        self._pending_preloads = {}
        self._scope_provider = None
        self._sound_evicted = None
        self._scope_assets = {}
        self._global_assets = set()
        self.preloads_per_frame = 2
    @property
    def root(self):return self._root
    def resolve(self,path):
        text=str(path)
        if text.startswith('res://'):text=text[6:]
        return (self.root/Path(text)).resolve()
    def _packed(self, path):
        return self._pack is not None and path.is_relative_to(self.root)

    def _cached_path(self, path):
        path = self.resolve(path)
        if self._scope_provider is not None:
            scope = self._scope_provider()
            if scope is None:
                self._global_assets.add(path)
            elif not scope.closed:
                self._scope_assets.setdefault(scope, set()).add(path)
        return path

    def _release_scope(self, scope):
        used = self._scope_assets.pop(scope, ())
        for path in used:
            if path not in self._global_assets and not any(path in paths for paths in self._scope_assets.values()):
                self.unload(path)

    def read_bytes(self, path):
        """Read an asset from the active pack or project filesystem."""
        path = self.resolve(path)
        if self._packed(path):
            return self._pack.read(path.relative_to(self.root).as_posix())
        return path.read_bytes()

    def is_file(self, path):
        """Return whether a path identifies an available resource."""
        path = self.resolve(path)
        if self._packed(path):
            return path.relative_to(self.root).as_posix() in self._pack
        return path.is_file()

    def _read_text(self, path):
        if self._packed(path):
            return self.read_bytes(path).decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        return path.read_text(encoding="utf-8-sig")

    def _native_asset(self, resource_type, path):
        if not self._packed(path):
            return resource_type.from_file(str(path))
        data = self.read_bytes(path)
        if resource_type is Font:
            data = _FONT_BUFFERS.setdefault(data, data)
        return resource_type.from_memory(data)

    def _prepare_asset(self, kind, path, cached_text=None):
        if kind in ('textures', 'fonts', 'sounds'):
            return self._native_asset({'textures': Image, 'fonts': Font, 'sounds': SoundBuffer}[kind], path)
        if kind == 'maps':
            from ..rendering.tiledparser import TiledParser
            return TiledParser.parse(path, resources=self)
        text = self._read_text(path) if cached_text is None else cached_text
        return (text, json.loads(text)) if kind == 'json' else text
    def get_texture(self,path,*,color_key=None):
        path=self._cached_path(path);key=(path,tuple(color_key[:3]) if color_key is not None else None)
        if key not in self._textures:
            if color_key is None:texture=self._native_asset(Texture, path)
            else:
                image=self._native_asset(Image, path)
                for y in range(int(image.size.y)):
                    for x in range(int(image.size.x)):
                        p=image[x,y]
                        if (p.r,p.g,p.b)==tuple(color_key[:3]):image[x,y]=Color.TRANSPARENT
                texture=Texture.from_image(image)
            self._textures[key]=texture
        return self._textures[key]
    def get_font(self,path):
        path=self._cached_path(path)
        if path not in self._fonts:self._fonts[path]=self._native_asset(Font, path)
        return self._fonts[path]
    def get_sound(self,path):
        path=self._cached_path(path)
        if path not in self._sounds:self._sounds[path]=self._native_asset(SoundBuffer, path)
        return self._sounds[path]
    def get_map(self,path):
        from ..rendering.tiledparser import TiledParser
        path=self._cached_path(path)
        if path not in self._maps:self._maps[path]=TiledParser.parse(path, resources=self)
        return deepcopy(self._maps[path])
    def load_map(self,path,*,collisions=False):
        from ..rendering.tilemap import TileMap
        return TileMap(self.get_map(path),resources=self,collisions=collisions)
    def get_text(self,path):
        path=self._cached_path(path)
        if path not in self._text:self._text[path]=self._read_text(path)
        return self._text[path]
    def get_json(self,path):
        path=self._cached_path(path)
        if path not in self._json:self._json[path]=json.loads(self.get_text(path))
        return deepcopy(self._json[path])
    def load_atlas(self, path):
        from ..rendering.atlas import SpriteAtlas

        path = self._cached_path(path)
        if path not in self._atlases:
            self._atlases[path] = SpriteAtlas.from_file(path, resources=self)
        return self._atlases[path]
    def preload(self,*paths):
        loaders = {'textures':self.get_texture, 'fonts':self.get_font, 'sounds':self.get_sound,
                   'maps':self.get_map, 'json':self.get_json, 'text':self.get_text}
        for path in paths:
            loaders[_ASSET_TYPES.get(Path(str(path)).suffix.lower(), 'text')](path)
        return self

    def _submit_preparation(self, prepare, *args):
        if self._preloader is None:
            self._preloader = ThreadPoolExecutor(max_workers=2, thread_name_prefix='doku2d-assets')
        return self._preloader.submit(prepare, *args)

    def _asset_cache(self, kind, path):
        return getattr(self, '_'+kind), (path, None) if kind == 'textures' else path

    @property
    def preloads_per_frame(self):
        """Maximum prepared assets applied by each Game.update call."""
        return self._preloads_per_frame

    @preloads_per_frame.setter
    def preloads_per_frame(self, value):
        if type(value) is not int or value < 1:
            raise ValueError('preloads_per_frame must be a positive integer')
        self._preloads_per_frame = value

    def preload_async(self, *paths):
        """Prepare assets in the background and return a PreloadRequest."""
        assets = {}
        for value in paths:
            path = self._cached_path(value)
            if path in assets:
                continue
            kind = _ASSET_TYPES.get(path.suffix.lower(), 'text')
            cache, key = self._asset_cache(kind, path)
            if path in self._pending_preloads:
                assets[path] = self._pending_preloads[path][2]
            else:
                completed = Future()
                if key in cache:
                    completed.set_result(None)
                else:
                    self._pending_preloads[path] = kind, None, completed
                assets[path] = completed
        self._start_preloads()
        return PreloadRequest(assets)

    def _start_preloads(self):
        slots = max(4, self.preloads_per_frame * 2)
        for path, (kind, prepared, completed) in self._pending_preloads.items():
            if not slots:
                break
            if prepared is None:
                prepared = self._submit_preparation(self._prepare_asset, kind, path, self._text.get(path))
                self._pending_preloads[path] = kind, prepared, completed
            slots -= 1

    def update_preloads(self):
        """Apply ready assets on the calling thread, up to the frame budget."""
        count = 0
        for path, (kind, prepared, completed) in tuple(self._pending_preloads.items()):
            if prepared is None:
                break
            if not prepared.done():
                continue
            del self._pending_preloads[path]
            cache, key = self._asset_cache(kind, path)
            try:
                if key not in cache:
                    value = prepared.result()
                    if kind == 'textures':
                        value = Texture.from_image(value)
                    elif kind == 'json':
                        text, value = value
                        self._text.setdefault(path, text)
                    cache[key] = value
                completed.set_result(None)
            except Exception as error:
                completed.set_exception(error)
            count += 1
            if count >= self.preloads_per_frame:
                break
        self._start_preloads()
        return count

    def _cancel_preload(self, path):
        pending = self._pending_preloads.pop(path, None)
        if pending is not None:
            _, prepared, completed = pending
            if prepared is not None:
                prepared.cancel()
            completed.cancel()

    @property
    def cache_info(self):
        return {name:len(getattr(self,'_'+name)) for name in ('textures','fonts','sounds','maps','json','text','atlases')}
    def unload(self,path):
        path=self.resolve(path)
        self._cancel_preload(path)
        sound = self._sounds.get(path)
        if sound is not None and self._sound_evicted is not None:
            self._sound_evicted(sound)
        unloaded_textures = []
        for key in tuple(self._textures):
            if key[0] == path:
                unloaded_textures.append(self._textures.pop(key))
        for cache in (self._fonts,self._sounds,self._maps,self._json,self._text,self._atlases):cache.pop(path,None)
        for key, atlas in tuple(self._atlases.items()):
            if any(atlas.texture is texture for texture in unloaded_textures):
                del self._atlases[key]
    def clear(self):
        for path in tuple(self._pending_preloads):
            self._cancel_preload(path)
        if self._preloader is not None:
            self._preloader.shutdown(wait=False, cancel_futures=True)
            self._preloader = None
        if self._sound_evicted is not None:
            for sound in self._sounds.values():
                self._sound_evicted(sound)
        for cache in (self._textures,self._fonts,self._sounds,self._maps,self._json,self._text,self._atlases):cache.clear()
        self._scope_assets.clear()
        self._global_assets.clear()


Resource=Resources
__all__=['Resources','Resource','PreloadRequest']
