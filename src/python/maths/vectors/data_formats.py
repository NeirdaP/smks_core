from dataclasses import dataclass
from math import sqrt
from typing import NamedTuple, Union, Iterator


@dataclass(frozen=True)
class Vector2D:
    x: float
    y: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return sqrt(self.x ** 2 + self.y ** 2)

    def scale(self, factor: Union[int, float]) -> "Vector2D":
        """Scales the vector by a given factor."""
        return Vector2D(self.x * factor, self.y * factor)

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y


@dataclass(frozen=True)
class Vector3D(Vector2D):
    z: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def scale(self, factor: Union[int, float]) -> "Vector3D":
        """Scales the vector by a given factor."""
        return Vector3D(self.x * factor, self.y * factor, self.z * factor)

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y
        yield self.z


@dataclass(frozen=True)
class Dimensions2D:
    width: float  # x-coordinate
    height: float  # y-coordinate


@dataclass(frozen=True)
class Dimensions3D(Dimensions2D):
    depth: float  # z-coordinate


class BoundingBox(NamedTuple):
    min_x: float  # Minimum x-coordinate (left)
    min_y: float  # Minimum y-coordinate (bottom)
    min_z: float
    max_x: float  # Maximum x-coordinate (right)
    max_y: float  # Maximum y-coordinate (top)
    max_z: float
