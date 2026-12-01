"""Local alpha masks composed on render textures."""

from math import isfinite

from sfml.graphics import BlendMode, CircleShape, Color, Factor, PrimitiveType, RenderStates, Sprite, Vertex, VertexArray

from ..core.entity import Entity
from .shader import _draw_fullscreen, draw_tinted_texture


class _Mask:
    pass


class CircleMask(_Mask):
    def __init__(self, *, center=(0, 0), radius):
        if not isfinite(radius) or radius <= 0:
            raise ValueError('Mask radius must be positive and finite')
        self._shape = CircleShape(radius, 48)
        x, y = Entity._vector(center)
        self._shape.position = (x-radius, y-radius)

    def _draw(self, target, resources, states):
        target.draw(self._shape, states)


class PolygonMask(_Mask):
    def __init__(self, points):
        from .tilecollision import convex_parts

        self._mesh = VertexArray(PrimitiveType.TRIANGLES)
        for part in convex_parts(points):
            for index in range(1, len(part)-1):
                for point in (part[0], part[index], part[index+1]):
                    self._mesh.append(Vertex(point, Color.WHITE))

    def _draw(self, target, resources, states):
        target.draw(self._mesh, states)


class TextureMask(_Mask):
    def __init__(self, path):
        self._path = path

    def _draw(self, target, resources, states):
        target.draw(Sprite(resources.get_texture(self._path)), states)


class _MaskPass:
    _multiply_alpha = BlendMode(Factor.ZERO, Factor.SRC_ALPHA)

    def __init__(self, game):
        self._game = game
        self._capture = self._alpha = None

    def render(self, target, mask, transform, draw, *, opacity=1):
        size, view = target.size, target.view
        game = self._game
        if self._capture is None or tuple(self._capture.size) != tuple(size):
            self._capture = game.create_render_texture(size)
            self._alpha = game.create_render_texture(size)
        capture, alpha = self._capture, self._alpha
        for surface in (capture, alpha):
            surface.reset_GL_states()
            surface.clear(Color.TRANSPARENT)
            surface.view = view
        draw(capture)
        mask._draw(alpha, game.resources, RenderStates(transform=transform))
        alpha.display()
        _draw_fullscreen(game, capture, Sprite(alpha.texture), RenderStates(blend_mode=self._multiply_alpha))
        capture.display()
        draw_tinted_texture(game, target, capture.texture, Color.WHITE, opacity)
