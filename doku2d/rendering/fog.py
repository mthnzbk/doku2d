"""Cell visibility and persistent exploration for top-down maps."""

from sfml.graphics import Color, PrimitiveType, Vertex, VertexArray

from ..core.entity import Entity
from .tilenavigation import tile_occupancy


def _line(start, end):
    x, y = start
    tx, ty = end
    dx, dy = abs(tx-x), -abs(ty-y)
    sx, sy = (1 if x < tx else -1), (1 if y < ty else -1)
    error = dx + dy
    while (x, y) != end:
        twice = 2*error
        if twice >= dy:
            x += sx
            error += dy
        if twice <= dx:
            y += sy
            error += dx
        yield x, y


class FogOfWar(Entity):
    """Track visible and visited cells, and draw fog over one TileMap."""

    def __init__(self, tilemap, observer, *, radius=8, blocked_layers=None,
                 unexplored=(0, 0, 0, 255), explored=(0, 0, 0, 145)):
        super().__init__()
        if type(radius) is not int or radius < 1:
            raise ValueError('Fog radius must be a positive number of cells')
        if not isinstance(observer, Entity) and not callable(observer):
            raise TypeError('Fog observer must be an Entity or position callback')
        self._map, self._observer, self._radius = tilemap, observer, radius
        self._blocked = blocked_layers if blocked_layers is None or isinstance(blocked_layers, str) else tuple(blocked_layers)
        self._unexplored, self._explored = Color(*unexplored), Color(*explored)
        self._visible_cells, self._seen_cells = frozenset(), set()
        self._origin = None
        self.z_index = 1000

    @property
    def visible_cells(self):
        return self._visible_cells

    @property
    def seen_cells(self):
        return frozenset(self._seen_cells)

    def _invalidate(self):
        self._origin = None

    def on_added(self):
        self._map.changed.connect(self._invalidate)
        self.update(0)

    def on_removed(self):
        self._map.changed.disconnect(self._invalidate)

    def _in_map(self, cell):
        width, height = self._map.map_size
        return self._map.infinite or not (width and height) or (0 <= cell[0] < width and 0 <= cell[1] < height)

    def update(self, dt):
        point = self._observer.position if isinstance(self._observer, Entity) else self._observer()
        origin = self._map.world_to_map(point)
        if self._origin == origin:
            return
        self._origin = origin
        x, y = origin
        radius = self._radius
        occupied = tile_occupancy(self._map, (x-radius, y-radius, x+radius+1, y+radius+1), self._blocked)
        cells = set()
        for dy in range(-radius, radius+1):
            for dx in range(-radius, radius+1):
                cell = (x+dx, y+dy)
                if dx*dx + dy*dy > radius*radius or not self._in_map(cell):
                    continue
                if all(point == cell or not occupied(point) for point in _line(origin, cell)):
                    cells.add(cell)
        self._visible_cells = frozenset(cells)
        self._seen_cells.update(cells)

    def render(self, target, states):
        w, h = target.size
        corners = [self._map.world_to_map(target.map_pixel_to_coords((x,y))) for x in (0,w) for y in (0,h)]
        xs, ys = zip(*corners)
        mesh = VertexArray(PrimitiveType.TRIANGLES)
        transform = self._map.transform
        for y in range(min(ys)-1, max(ys)+2):
            for x in range(min(xs)-1, max(xs)+2):
                cell = (x,y)
                if cell in self._visible_cells or not self._in_map(cell):
                    continue
                color = self._explored if cell in self._seen_cells else self._unexplored
                points = [(x,y), (x+1,y), (x+1,y+1), (x,y+1)]
                for index in (0,1,2,0,2,3):
                    mesh.append(Vertex(transform.transform_point(self._map._grid_local(*points[index])), color))
        if len(mesh):
            target.draw(mesh, states)
