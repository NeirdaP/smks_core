from math import sqrt
from typing import Union, NamedTuple


class Vector2(NamedTuple):
    x: float
    y: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return sqrt(self.x ** 2 + self.y ** 2)

    def scale(self, factor: Union[int, float]) -> "Vector2":
        """Scales the vector by a given factor."""
        return Vector2(self.x * factor, self.y * factor)

    def divide(self, divisor: Union[int, float]) -> "Vector2":
        """Returns a new vector with its components divided by the given divisor."""
        if divisor == 0:
            raise ValueError("Cannot divide by zero.")
        return Vector2(self.x / divisor, self.y / divisor)


class Vector3(NamedTuple):
    x: float
    y: float
    z: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return sqrt(self.x ** 2 + self.y ** 2 + self.z ** 2)

    def scale(self, factor: Union[int, float]) -> "Vector3":
        """Scales the vector by a given factor."""
        return Vector3(self.x * factor, self.y * factor, self.z * factor)


class Dimensions2(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate

    def subtract(self, value):
        return Dimensions2(self.width - value, self.height - value)

    def add(self, value):
        return Dimensions2(self.width + value, self.height + value)

    def scale(self, factor: Union[int, float]) -> "Dimensions2":
        """Scales the vector by a given factor."""
        return Dimensions2(self.width * factor, self.height * factor)

    def center(self):
        return Dimensions2(self.width * 0.5, self.height * 0.5)


class Dimensions3(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate
    depth: float  # z-coordinate


class BoundingBox2(NamedTuple):
    min_x: float  # Minimum x-coordinate (left)
    min_y: float  # Minimum y-coordinate (bottom)
    max_x: float  # Maximum x-coordinate (right)
    max_y: float  # Maximum y-coordinate (top)


class BoundingBox3(NamedTuple):
    min_x: float  # Minimum x-coordinate (left)
    min_y: float  # Minimum y-coordinate (bottom)
    min_z: float
    max_x: float  # Maximum x-coordinate (right)
    max_y: float  # Maximum y-coordinate (top)
    max_z: float
