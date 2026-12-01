"""Game-owned connections between existing physics bodies."""

from math import isfinite, radians

import pymunk

from ..core.entity import Entity


class _Joint(Entity):
    def __init__(self, first, second, *, collide=False):
        super().__init__()
        if first is second or any(not getattr(body, '_is_physics_body', False) or body._is_area
                                  for body in (first, second)):
            raise ValueError('A joint needs two different physical bodies')
        self._bodies = (first, second)
        self._collide = bool(collide)
        self.visible = False

    def on_added(self):
        if any(body.game is not self.game or body._native_body is None for body in self._bodies):
            raise ValueError('Add both joint bodies to the same game first')
        self.game.physics._attach_joint(self)

    def on_removed(self):
        self.game.physics._detach_joint(self)

    def _constraints(self):
        first, second = (body._native_body for body in self._bodies)
        constraints = self._create(first, second)
        for constraint in constraints:
            constraint.collide_bodies = self._collide
        return constraints


class HingeJoint(_Joint):
    """Join two bodies at a world point, with optional relative angles in degrees."""

    def __init__(self, first, second, *, anchor, limits=None, collide=False):
        super().__init__(first, second, collide=collide)
        self._anchor = tuple(self._vector(anchor))
        self._limits = None if limits is None else tuple(limits)
        if self._limits is not None:
            lower, upper = self._limits
            if not all(isfinite(angle) for angle in (lower, upper)) or lower > upper:
                raise ValueError('Joint angles must be finite and ordered')
        self._local_anchors = None

    def _create(self, first, second):
        if self._local_anchors is None:
            self._local_anchors = (first.world_to_local(self._anchor), second.world_to_local(self._anchor))
        hinge = pymunk.PivotJoint(first, second, *self._local_anchors)
        if self._limits is None:
            return (hinge,)
        return hinge, pymunk.RotaryLimitJoint(first, second, *map(radians, self._limits))


class RopeJoint(_Joint):
    """Limit the distance between two local anchors."""

    def __init__(self, first, second, *, max_length, anchors=((0, 0), (0, 0)), collide=False):
        super().__init__(first, second, collide=collide)
        if not isfinite(max_length) or max_length <= 0:
            raise ValueError('Rope length must be positive and finite')
        start, end = anchors
        self._anchors = (tuple(self._vector(start)), tuple(self._vector(end)))
        self._length = max_length

    def _create(self, first, second):
        return (pymunk.SlideJoint(first, second, *self._anchors, 0, self._length),)


class SpringJoint(_Joint):
    """Pull two local anchors toward their rest distance with damping."""

    def __init__(self, first, second, *, rest_length, stiffness=100, damping=12,
                 anchors=((0, 0), (0, 0)), collide=False):
        super().__init__(first, second, collide=collide)
        if any(not isfinite(value) or value < 0 for value in (rest_length, stiffness, damping)):
            raise ValueError('Spring parameters must be finite and nonnegative')
        start, end = anchors
        self._anchors = (tuple(self._vector(start)), tuple(self._vector(end)))
        self._parameters = (rest_length, stiffness, damping)

    def _create(self, first, second):
        return (pymunk.DampedSpring(first, second, *self._anchors, *self._parameters),)
