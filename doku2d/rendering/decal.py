"""A bounded layer of world-space footprint and impact textures."""

from collections import deque
from math import isfinite

from sfml.graphics import Color, Sprite

from ..core.entity import Entity


class DecalLayer(Entity):
    def __init__(self, *, limit=200):
        super().__init__()
        if type(limit) is not int or limit < 1:
            raise ValueError('Decal limit must be a positive integer')
        self._decals = deque(maxlen=limit)
        self._time = 0

    def stamp(self, path, *, position, rotation=0, lifetime=4, fade=0.5):
        """Leave a centered mark in world coordinates."""
        if self.game is None:
            raise RuntimeError('Add the decal layer to the game first')
        if lifetime is not None and (not isfinite(lifetime) or lifetime <= 0):
            raise ValueError('Lifetime must be positive or None')
        if not isfinite(fade) or fade < 0 or not isfinite(rotation):
            raise ValueError('Rotation and fade must be finite, with nonnegative fade')
        with self.game._using_scope(self.scope):
            texture = self.game.resources.get_texture(path)
        sprite = Sprite(texture)
        sprite.origin = texture.size / 2
        sprite.position = self._vector(position)
        sprite.rotation = rotation
        expires = float('inf') if lifetime is None else self._time+lifetime
        self._decals.append((sprite, texture, expires, fade if lifetime is None else min(fade,lifetime)))

    def clear(self):
        self._decals.clear()

    def _advance(self, dt):
        self._time += dt
        if any(expires <= self._time for _, _, expires, _ in self._decals):
            self._decals = deque((item for item in self._decals if item[2] > self._time), maxlen=self._decals.maxlen)

    def render(self, target, states):
        for sprite, _, expires, fade in self._decals:
            alpha = min(1, max(0, (expires-self._time)/fade)) if fade else 1
            sprite.color = Color(255,255,255,round(alpha*255))
            target.draw(sprite, states)

    def on_removed(self):
        self.clear()
