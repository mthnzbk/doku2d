"""Create the tutorial chime from the game directory using only Python."""

from array import array
from math import pi, sin
from pathlib import Path
import sys
from wave import open as open_wave


sample_rate = 22050
sample_count = sample_rate // 5
samples = array('h', (
    int(8000 * (1 - index / sample_count) * sin(2 * pi * 660 * index / sample_rate))
    for index in range(sample_count)
))
if sys.byteorder == 'big':
    samples.byteswap()

path = Path('assets/chime.wav')
with open_wave(str(path), 'wb') as output:
    output.setnchannels(1)
    output.setsampwidth(2)
    output.setframerate(sample_rate)
    output.writeframes(samples.tobytes())
print(path)
