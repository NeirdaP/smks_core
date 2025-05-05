from dataclasses import dataclass
from typing import Union, Tuple


@dataclass
class Color:
    """0 to 255 rgb color data class"""
    r: float
    g: float
    b: float

    def __post_init__(self):
        # Convert from int to float if needed
        self.r = self._normalize_channel(self.r)
        self.g = self._normalize_channel(self.g)
        self.b = self._normalize_channel(self.b)

    @staticmethod
    def _normalize_channel(value: Union[int, float]) -> float:
        if isinstance(value, int):
            if not 0 <= value <= 255:
                raise ValueError(
                    f"Integer color values must be in [0, 255], got {value}")
            return value / 255
        elif isinstance(value, float):
            if not 0.0 <= value <= 1.0:
                raise ValueError(
                    f"Float color values must be in [0.0, 1.0], got {value}")
            return value
        else:
            raise TypeError(
                f"Color channel must be int or float, got {type(value)}")

    def as_int_tuple(self) -> Tuple[int, int, int]:
        return (
            round(self.r * 255),
            round(self.g * 255),
            round(self.b * 255)
        )

    def as_float_tuple(self) -> Tuple[float, float, float]:
        return self.r, self.g, self.b

    def __iter__(self):
        yield from self.as_float_tuple()

    def __repr__(self):
        int_vals = self.as_int_tuple()
        return f'Color(r={int_vals[0]}, g={int_vals[1]}, b={int_vals[2]})'
