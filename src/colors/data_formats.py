from dataclasses import dataclass
from typing import Iterator, Union


@dataclass
class IntegerColor:
    """0 to 255 rgb color data class"""
    r: int
    g: int
    b: int

    def __post_init__(self):
        """"""
        self.r = self._float_to_int(self.r)
        self.g = self._float_to_int(self.g)
        self.b = self._float_to_int(self.b)

    def as_float(self) -> 'FloatColor':
        """Return a new IntegerColor with float RGB values in range [0, 1]."""
        return FloatColor(self.r, self.g, self.b)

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

    def __iter__(self) -> Iterator[int]:
        """Allows unpacking of IntegerColor like a NamedTuple."""
        yield self.r
        yield self.g
        yield self.b

    def __repr__(self):
        return f'IntegerColor(r={self.r}, g={self.g}, b={self.b})'


@dataclass
class FloatColor:
    """0.0 to 1.0 rgb color data class"""
    r: float
    g: float
    b: float

    def __post_init__(self):
        """Normalize inputs to 0-1 range and convert to floats"""
        self.r = self._int_to_float(self.r)
        self.g = self._int_to_float(self.g)
        self.b = self._int_to_float(self.b)

    def as_int(self) -> 'IntegerColor':
        """Return a new IntegerColor with int RGB values in range [0, 255]."""
        return IntegerColor(self.r, self.g, self.b)

    @staticmethod
    def _int_to_float(value: Union[int, float]) -> float:
        if isinstance(value, float):
            if not 0 <= value <= 1:
                raise ValueError('Expected rgb float values in range [0:1], '
                                 f'got: {value}')
            return value
        elif isinstance(value, int):
            if not 0 <= value <= 255:
                raise ValueError('Expected rgb int values in range [0:255], '
                                 f'got: {value}')
            return float(value) / 255

    def __iter__(self) -> Iterator[float]:
        """Allows unpacking of FloatColor like a NamedTuple."""
        yield self.r
        yield self.g
        yield self.b

    def __repr__(self):
        return f'FloatColor(r={self.r}, g={self.g}, b={self.b})'
