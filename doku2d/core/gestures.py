"""Opt-in gestures on touches that the UI has not captured."""

from math import hypot
from time import perf_counter

from sfml.window import Event


class _Gestures:
    _kinds = {'pinch', 'swipe_left', 'swipe_right', 'swipe_up', 'swipe_down', 'long_press'}

    def __init__(self, owner):
        self.owner = owner
        self.bindings = {}
        self.clear()

    def clear(self):
        self.touches = {}
        self.values = {}
        self.pinch_distance = None

    def pulse(self, kind, value=1):
        for action, name in self.bindings.items():
            if name == kind:
                self.values[action] = self.values.get(action, 0)+value
                self.owner.action_press(action, min(1, abs(self.values[action])), source=self)

    def event(self, event, point, *, consumed):
        if not self.bindings:
            return False
        point = tuple(point) if point is not None else None
        finger, kind = event.finger, event.type
        if kind == Event.TOUCH_BEGAN and not consumed and point is not None:
            self.touches[finger] = [point, point, perf_counter(), bool(self.touches)]
            if len(self.touches) > 1:
                for touch in self.touches.values():
                    touch[3] = True
                self._pinch()
            return True
        touch = self.touches.get(finger)
        if touch is None:
            return False
        if point is not None:
            touch[1] = point
        if kind == Event.TOUCH_MOVED:
            self._pinch()
        elif kind == Event.TOUCH_ENDED:
            del self.touches[finger]
            self.pinch_distance = None
            start, end, _, used = touch
            end_x, end_y = end[0]-start[0], end[1]-start[1]
            if not used and hypot(end_x, end_y) >= 32:
                name = ('right' if end_x > 0 else 'left') if abs(end_x) >= abs(end_y) else ('down' if end_y > 0 else 'up')
                self.pulse('swipe_'+name)
        return True

    def _pinch(self):
        if len(self.touches) != 2:
            self.pinch_distance = None
            return
        (x1,y1), (x2,y2) = (touch[1] for touch in self.touches.values())
        distance = hypot(x2-x1, y2-y1)
        if self.pinch_distance and distance:
            self.pulse('pinch', distance/self.pinch_distance-1)
        self.pinch_distance = distance

    def update(self):
        if len(self.touches) == 1:
            touch, = self.touches.values()
            start, position, timestamp, used = touch
            if not used and hypot(position[0]-start[0], position[1]-start[1]) < 12 and perf_counter()-timestamp >= .5:
                touch[3] = True
                self.pulse('long_press')

    def end_frame(self):
        for action in self.values:
            self.owner.action_release(action, source=self)
        self.values.clear()
