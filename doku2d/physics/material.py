"""Reusable contact coefficients for bodies and Tiled geometry."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class PhysicsMaterial:
    friction: float = 0.7
    elasticity: float = 0.0

    def __post_init__(self):
        if any(not isfinite(value) or value < 0 for value in (self.friction, self.elasticity)):
            raise ValueError('Material coefficients must be finite and nonnegative')
