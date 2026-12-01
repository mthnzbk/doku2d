"""Navigation on overlapping tile levels with explicit links between them."""

from heapq import heappop, heappush
from math import isfinite, sqrt

from ..core.entity import Entity
from ..core.signal import Signal
from .tilemap import coordinates


class LayeredNavigation:
    def __init__(self, tilemap):
        self._map = tilemap
        self._layers = {}
        self._links = {}

    def add_layer(self, name, *, walkable, blocked=(), collision_layer=1, collision_mask=0xffffffff):
        """Register one walkable tile layer and optional obstacle layers and physics masks."""
        names = (blocked,) if isinstance(blocked, str) else tuple(blocked)
        if not isinstance(name, str) or not name or name in self._layers:
            raise ValueError('Navigation layer names must be unique and nonempty')
        if any(type(value) is not int or not 0 <= value <= 0xffffffff for value in (collision_layer, collision_mask)):
            raise ValueError('Collision filters must be 32-bit masks')
        self._layers[name] = (self._map.layers[walkable], tuple(self._map.layers[key] for key in names),
                              collision_layer, collision_mask)

    def _node(self, node):
        name, x, y = node
        self._layers[name]
        return name, *coordinates((x, y))

    def _walkable(self, node):
        layer, x, y = node
        walkable, blocked, _, _ = self._layers[layer]
        point = (x, y)
        return point in walkable.cells and all(point not in obstacle.cells for obstacle in blocked)

    def connect(self, start, end, *, bidirectional=True):
        """Connect (layer, x, y) endpoints across a ramp, stairway or doorway."""
        start, end = self._node(start), self._node(end)
        if start == end or not (self._walkable(start) and self._walkable(end)):
            raise ValueError('A navigation link needs distinct walkable endpoints')
        self._links.setdefault(start, set()).add(end)
        if bidirectional:
            self._links.setdefault(end, set()).add(start)

    def find_path(self, start, goal, *, diagonal=False, max_nodes=16384):
        """Return a route of (layer, x, y) cells, including the endpoints."""
        start, goal = self._node(start), self._node(goal)
        if not self._walkable(start) or not self._walkable(goal):
            return []
        straight = ((1, 0), (0, 1), (-1, 0), (0, -1))
        corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
        directions = straight + corners if diagonal else straight
        queue, parents, distance = [(0, start)], {}, {start: 0}
        expanded = 0
        while queue and expanded < max_nodes:
            cost, current = heappop(queue)
            if cost != distance[current]:
                continue
            if current == goal:
                path = [goal]
                while path[-1] != start:
                    path.append(parents[path[-1]])
                return path[::-1]
            expanded += 1
            layer, x, y = current
            neighbors = [(target, 1) for target in sorted(self._links.get(current, ()))]
            for dx, dy in directions:
                corner = dx != 0 and dy != 0
                if not corner or (self._walkable((layer, x+dx, y)) and self._walkable((layer, x, y+dy))):
                    neighbors.append(((layer, x+dx, y+dy), sqrt(2) if corner else 1))
            for candidate, length in neighbors:
                next_cost = cost + length
                if self._walkable(candidate) and next_cost < distance.get(candidate, float('inf')):
                    parents[candidate], distance[candidate] = current, next_cost
                    heappush(queue, (next_cost, candidate))
        return []

    def set_body_layer(self, body, layer):
        """Set a body's collision filters for one navigation layer."""
        _, _, body.collision_layer, body.collision_mask = self._layers[layer]

    def follow(self, body, start_layer, goal, *, speed=120, diagonal=False):
        """Add a follower to a floating CharacterBody and switch filters at links."""
        if body.game is None or body.game is not self._map.game or getattr(body, 'motion_mode', None) != 'floating':
            raise ValueError('Layered following needs a floating character in the map game')
        start = (start_layer, *self._map.world_to_map(body.position))
        route = self.find_path(start, goal, diagonal=diagonal)
        if not route:
            return None
        self.set_body_layer(body, start_layer)
        return body.game.add(_LayeredFollower(self, body, route, speed), scope=body.scope)


class _LayeredFollower(Entity):
    arrived = Signal()

    def __init__(self, navigation, body, route, speed):
        super().__init__()
        if not isfinite(speed) or speed <= 0:
            raise ValueError('Navigation speed must be positive and finite')
        self.visible = False
        self._navigation, self._body, self._route, self._speed = navigation, body, route, speed
        self._index = 0

    def physics_update(self, dt):
        body = self._body
        if body.game is not self.game or self._navigation._map.game is not self.game:
            self.game.remove(self)
            return
        while self._index < len(self._route):
            layer, x, y = self._route[self._index]
            delta = self._navigation._map.map_to_world((x, y)) - body.position
            length = (delta.x**2 + delta.y**2)**0.5
            if length > 0.25:
                body.velocity = delta * min(self._speed/length, 1/dt)
                return
            self._navigation.set_body_layer(body, layer)
            self._index += 1
        self.arrived.emit()
        self.game.remove(self)

    def on_removed(self):
        if self._body.game is self.game:
            self._body.velocity = (0, 0)
