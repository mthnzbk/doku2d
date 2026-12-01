"""Smooth world routes sampled by distance rather than control-point index."""

from bisect import bisect_right
from math import atan2, degrees, hypot, isfinite

from sfml.system import Vector2

from ..core.entity import Entity
from ..core.signal import Signal


class Path2D:
    def __init__(self, points, *, closed=False, samples=16):
        vertices = tuple(tuple(Entity._vector(point)) for point in points)
        if len(vertices) < 2 or type(samples) is not int or samples < 2:
            raise ValueError('A path needs at least two points and two samples per segment')
        distances, positions = [0.0], [vertices[0]]
        length = len(vertices)

        def vertex(index):
            return vertices[index % length] if closed else vertices[min(length-1, max(0,index))]

        for index in range(length if closed else length-1):
            a,b,c,d = (vertex(i) for i in (index-1,index,index+1,index+2))
            for sample in range(1,samples+1):
                t = sample/samples
                point = tuple(.5*(2*q + (-p+r)*t + (2*p-5*q+4*r-s)*t*t + (-p+3*q-3*r+s)*t*t*t)
                              for p,q,r,s in zip(a,b,c,d))
                distance = hypot(point[0]-positions[-1][0], point[1]-positions[-1][1])
                if distance > 1e-9:
                    distances.append(distances[-1]+distance)
                    positions.append(point)
        if len(positions) < 2:
            raise ValueError('A path must have nonzero length')
        self._distances, self._positions, self._closed = distances, positions, bool(closed)

    @property
    def length(self):
        return self._distances[-1]

    def _segment(self, distance):
        if not isfinite(distance):
            raise ValueError('Path distance must be finite')
        distance = min(self.length, max(0, distance))
        index = min(len(self._distances)-2, bisect_right(self._distances, distance)-1)
        a, b = self._positions[index:index+2]
        progress = (distance-self._distances[index])/(self._distances[index+1]-self._distances[index])
        return Vector2(*a), Vector2(*b), progress

    def sample(self, distance):
        """Position at the given distance along the curve, in world units."""
        a,b,t = self._segment(distance)
        return a+(b-a)*t

    def heading(self, distance):
        a,b,_ = self._segment(distance)
        return degrees(atan2(b.y-a.y, b.x-a.x))


class PathMotion(Entity):
    finished = Signal()

    def __init__(self, target, path, *, speed=100, mode='once', face_motion=False):
        super().__init__()
        if not isinstance(target, Entity) or not isinstance(path, Path2D):
            raise TypeError('Path motion needs an Entity and a Path2D')
        if not isfinite(speed) or speed <= 0 or mode not in ('once', 'loop', 'ping_pong'):
            raise ValueError('Path motion needs a positive speed and valid mode')
        self._target, self._path, self._speed = target, path, speed
        self._mode, self._face_motion = mode, face_motion
        self._distance = 0
        self.visible = False

    def on_added(self):
        if self._target.game is not self.game:
            raise ValueError('Add the path target to the game first')
        self._target.position = self._path.sample(0)

    def update(self, dt):
        if self._target.game is not self.game:
            self.game.remove(self)
            return
        length = self._path.length
        self._distance += self._speed*dt
        reverse = False
        if self._mode == 'ping_pong':
            position = self._distance % (2*length)
            reverse = position > length
            distance = 2*length-position if reverse else position
        elif self._mode == 'loop':
            distance = self._distance % length
        else:
            distance = min(length,self._distance)
        self._target.position = self._path.sample(distance)
        if self._face_motion:
            self._target.rotation = self._path.heading(distance)+(180 if reverse else 0)
        if self._mode == 'once' and distance == length:
            self.game.remove(self)
            self.finished.emit()
