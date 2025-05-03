from dataclasses import dataclass
from typing import Iterator, Union



@dataclass
class IntegerColor:
    r: int
    g: int
    b: int

    def __init__(self, r: float, g: float, b: float):

        # Normalize inputs to 0-255 range and convert to integers
        self.r = self._float_to_int(r)
        self.g = self._float_to_int(g)
        self.b = self._float_to_int(b)

    def __iter__(self) -> Iterator[int]:
        """Allows unpacking of IntegerColor like a NamedTuple."""
        yield self.r
        yield self.g
        yield self.b

    @staticmethod
    def _float_to_int(value: Union[int, float]) -> int:
        if isinstance(value, float):
            if not 0 <= value <= 1:
                raise ValueError('Expected rgb float values in range [0:1], '
                                 f'got: {value}')
            return round(value * 255)
        elif isinstance(value, int):
            if not 0 <= value <= 255:
                raise ValueError('Expected rgb int values in range [0:255], '
                                 f'got: {value}')
            return value

    def as_float(self):
        """Return a new IntegerColor with float RGB values in range [0, 1]."""
        return self.r / 255, self.g / 255, self.b / 255
