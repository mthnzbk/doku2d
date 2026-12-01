"""Cooperative gameplay coroutines driven by the game's frame clock."""

from inspect import iscoroutine
from math import isfinite


class _Wait:
    def __init__(self, *, seconds=0, signal=None, unscaled=False):
        if not isfinite(seconds) or seconds < 0:
            raise ValueError('Wait duration must be finite and nonnegative')
        self.seconds = seconds
        self.signal = signal
        self.unscaled = unscaled

    def __await__(self):
        return (yield self)


class GameTask:
    """A coroutine resumed by Game.update until it finishes or is cancelled."""

    def __init__(self, game, coroutine, scope):
        if not iscoroutine(coroutine):
            raise TypeError('Game tasks require an async function call')
        self._game = game
        self._scope = scope
        self._coroutine = coroutine
        self._waiting = None
        self._connection = None
        self._ready = True
        self._value = None
        self._running = False

    @property
    def done(self):
        return self not in self._game._tasks

    def _detach(self):
        if self._connection is not None:
            self._waiting.signal.disconnect(self._connection)
            self._connection = None

    def cancel(self):
        self._game._tasks.pop(self, None)
        self._detach()
        if not self._running:
            self._coroutine.close()

    def _signal_received(self, *args, **kwargs):
        self._value = (args, kwargs)
        self._ready = True

    def _step(self, dt, unscaled_dt):
        if self._waiting is not None and self._waiting.signal is None:
            self._remaining -= unscaled_dt if self._waiting.unscaled else dt
            self._ready = self._remaining <= 1e-9
        if not self._ready or self.done:
            return
        self._detach()
        self._running = True
        try:
            with self._game._using_scope(self._scope):
                waiting = self._coroutine.send(self._value)
            if not isinstance(waiting, _Wait):
                raise TypeError('Await game.wait() or game.wait_signal() in a game task')
            self._waiting = waiting
            self._remaining = waiting.seconds
            self._ready = False
            self._value = None
            if not self.done and waiting.signal is not None:
                self._connection = waiting.signal.connect(self._signal_received, one_shot=True)
        except StopIteration:
            self._game._tasks.pop(self, None)
        except BaseException:
            self._game._tasks.pop(self, None)
            raise
        finally:
            self._running = False
            if self.done:
                self.cancel()
