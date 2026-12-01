"""Short buffered audio effects shared by the mixer."""

from array import array
from math import exp, isfinite, pi

from sfml.audio import Chunk, SoundBuffer

from ..core.entity import Entity


class AudioReverbZone(Entity):
    def __init__(self, *, position=(0,0), size, bus='SFX', wet=.35, fade=.25):
        super().__init__()
        self.position = position
        self._size = self._vector(size)
        if min(self._size) <= 0 or not isfinite(wet) or not 0 <= wet <= 1 or not isfinite(fade) or fade < 0:
            raise ValueError('Reverb zone needs a positive size, wet gain in [0,1] and nonnegative fade')
        self._bus, self._wet, self._fade = bus, wet, fade
        self.visible = False

    def on_added(self):
        self.game.audio[self._bus]
        self.game.audio._reverb_zones.add(self)

    def on_removed(self):
        self.game.audio._reverb_zones.discard(self)

    def _contains(self, position):
        delta = position-self.position
        return abs(delta.x) <= self._size.x/2 and abs(delta.y) <= self._size.y/2


def _buffer_effect(source, name, loop):
    input_samples = array('h')
    input_samples.frombytes(source.samples.data)
    channels, rate = source.channel_count, source.sample_rate
    if name == 'lowpass':
        gain = 1-exp(-2*pi*1000/rate)
        history = [0.0]*channels
        result = array('h')
        for index, sample in enumerate(input_samples):
            channel = index % channels
            history[channel] += gain*(sample-history[channel])
            result.append(round(history[channel]))
    else:
        taps = [(round(rate*delay)*channels, gain) for delay,gain in ((.027,.33),(.061,.26),(.104,.19),(.159,.13))]
        length = len(input_samples)
        result = array('h', [0]) * (length if loop else length+taps[-1][0])
        for delay, gain in taps:
            for index, sample in enumerate(input_samples):
                destination = (index+delay)%length if loop else index+delay
                result[destination] += round(sample*gain)
    return SoundBuffer.from_samples(Chunk(result.tobytes()), channels, rate, source.channel_map)
