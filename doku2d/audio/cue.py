from math import isfinite
from pathlib import Path
from random import choice, uniform

from sfml.audio import SoundBuffer


class SoundCue:
    """Choose a sound variant and pitch multiplier at each play."""

    def __init__(self, variants, *, pitch_range=(1, 1)):
        self._variants = tuple(variants)
        if not self._variants or any(not isinstance(value, (str, Path, SoundBuffer)) for value in self._variants):
            raise ValueError('A sound cue needs sound paths or buffers')
        low, high = pitch_range
        if not isfinite(low) or not isfinite(high) or not 0 < low <= high:
            raise ValueError('Pitch range must be positive and ordered')
        self._pitch_range = (low, high)

    def _select(self):
        return choice(self._variants), uniform(*self._pitch_range)
