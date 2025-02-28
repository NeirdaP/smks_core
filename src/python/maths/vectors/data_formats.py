from math import sqrt
from typing import NamedTuple, Union


class Vector2D(NamedTuple):
    x: float  # x-coordinate
    y: float  # y-coordinate


class Vector3D(NamedTuple):
    x: float  # x-coordinate
    y: float  # y-coordinate
    z: float  # z-coordinate

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the dimension vector."""
        return sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def scale(self, factor: Union[int, float]) -> "Vector3D":
        """Scales the dimensions by a given factor."""
        return Vector3D(self.x * factor, self.y * factor, self.z * factor)


class Dimensions(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate
    depth: float  # z-coordinate


class BoundingBox(NamedTuple):
    min_x: float  # Minimum x-coordinate (left)
    min_y: float  # Minimum y-coordinate (bottom)
    min_z: float
    max_x: float  # Maximum x-coordinate (right)
    max_y: float  # Maximum y-coordinate (top)
    max_z: float
