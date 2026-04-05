from __future__ import annotations

import math
from math import hypot
from typing import Union, NamedTuple


class Vector2(NamedTuple):
    x: float
    y: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return hypot(self.x, self.y)

    def absolute(self) -> Vector2:
        return Vector2(abs(self.x), abs(self.y))

    def normalize(self) -> Vector2:
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize the zero vector.")
        return self / mag

    def distance_to(self, other: Vector2) -> float:
        if not isinstance(other, Vector2):
            raise TypeError("distance_to expects a Vector2")
        return (self - other).magnitude()

    # ----- Arithmetic operators -----
    def __abs__(self) -> float:
        return self.magnitude()

    def __neg__(self) -> Vector2:
        return Vector2(-self.x, -self.y)

    def __add__(self, other: Vector2) -> Vector2:
        if isinstance(other, Vector2):
            return Vector2(self.x + other.x, self.y + other.y)
        return NotImplemented

    def __sub__(self, other: Vector2) -> Vector2:
        if isinstance(other, Vector2):
            return Vector2(self.x - other.x, self.y - other.y)
        return NotImplemented

    def __mul__(self, other: int | float | Vector2) -> Vector2:
        """
        Performs either a hadamard or scalar multiplication depending on input.
        """
        if isinstance(other, (int, float)):  # scalar multiplication
            return Vector2(self.x * other, self.y * other)
        if isinstance(other, Vector2):  # Hadamard product (term to term)
            return Vector2(self.x * other.x, self.y * other.y)
        return NotImplemented

    def __rmul__(self, other: int | float) -> Vector2:
        return self.__mul__(other)

    def __truediv__(self, scalar: float | int) -> Vector2:
        if scalar == 0:
            raise ValueError("Cannot divide by zero.")
        return Vector2(self.x / scalar, self.y / scalar)

    # ----- Dot and cross -----
    def __matmul__(self, other: Vector2) -> float:
        """Performs a dot product operation using the @ operator"""
        if isinstance(other, Vector2):
            return self.x * other.x + self.y * other.y
        return NotImplemented

    def __xor__(self, other: Vector2) -> float:
        """Returns the scalar 2D cross product (signed area)."""
        if isinstance(other, Vector2):
            return self.x * other.y - self.y * other.x
        return NotImplemented


class Vector3(NamedTuple):
    x: float
    y: float
    z: float

    # ----- Basic properties -----
    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return hypot(self.x, self.y, self.z)

    def absolute(self) -> Vector3:
        return Vector3(abs(self.x), abs(self.y), abs(self.z))

    def normalize(self) -> Vector3:
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize the zero vector.")
        return self / mag

    def distance_to(self, other: Vector3) -> float:
        if not isinstance(other, Vector3):
            raise TypeError("distance_to expects a Vector3")
        return (self - other).magnitude()

    # ----- Arithmetic operators -----
    def __abs__(self) -> float:
        return self.magnitude()

    def __neg__(self) -> Vector3:
        return Vector3(-self.x, -self.y, -self.z)

    def __add__(self, other: Vector3) -> Vector3:
        if isinstance(other, Vector3):
            return Vector3(self.x + other.x, self.y + other.y,
                           self.z + other.z)
        return NotImplemented

    def __sub__(self, other: Vector3) -> Vector3:
        if isinstance(other, Vector3):
            return Vector3(self.x - other.x,
                           self.y - other.y,
                           self.z - other.z)
        return NotImplemented

    def __mul__(self, other: int | float | Vector3) -> Vector3:
        """
        Performs either a hadamard or scalar multiplication depending on input.
        """
        if isinstance(other, (int, float)):  # scalar multiplication
            return Vector3(self.x * other, self.y * other, self.z * other)
        if isinstance(other, Vector3): # Hadamard product (term to term)
            return Vector3(self.x * other.x,
                           self.y * other.y,
                           self.z * other.z)
        return NotImplemented

    def __rmul__(self, other: int | float) -> Vector3:
        return self.__mul__(other)

    def __truediv__(self, scalar: float | int) -> Vector3:
        if scalar == 0:
            raise ValueError("Cannot divide by zero.")
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)

    # ----- Dot and cross -----
    def __matmul__(self, other: Vector3) -> float:
        """Performs a dot product operation using the @ operator"""
        if isinstance(other, Vector3):
            return self.x * other.x + self.y * other.y + self.z * other.z
        return NotImplemented

    def __xor__(self, other: Vector3) -> Vector3:
        """Performs a cross product operation using the ^ operator"""
        if isinstance(other, Vector3):
            return Vector3(self.y * other.z - self.z * other.y,
                           self.z * other.x - self.x * other.z,
                           self.x * other.y - self.y * other.x)
        return NotImplemented


class Dimensions2(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate

    def shrink(self, amount: float) -> Dimensions2:
        return Dimensions2(self.width - amount, self.height - amount)

    def center(self) -> Dimensions2:
        return Dimensions2(self.width * 0.5, self.height * 0.5)

    # ----- Arithmetic operators -----
    def __add__(self, other: Dimensions2) -> Dimensions2:
        if isinstance(other, Dimensions2):
            return Dimensions2(self.width + other.width,
                               self.height + other.height)
        return NotImplemented

    def __sub__(self, other: Dimensions2) -> Dimensions2:
        if isinstance(other, Dimensions2):
            return Dimensions2(self.width - other.width,
                               self.height - other.height)
        return NotImplemented

    def __mul__(self, other: int | float | Dimensions2) -> Dimensions2:
        """
        Performs either a hadamard or scalar multiplication depending on input.
        """
        if isinstance(other, (int, float)):  # scalar multiplication
            return Dimensions2(self.width * other, self.height * other)
        if isinstance(other, Dimensions2):  # Hadamard product (term to term)
            return Dimensions2(self.width * other.width,
                               self.height * other.height)
        return NotImplemented

    def __rmul__(self, other: int | float) -> Dimensions2:
        return self.__mul__(other)

    def __truediv__(self, scalar: float | int) -> Dimensions2:
        if scalar == 0:
            raise ValueError("Cannot divide by zero.")
        return Dimensions2(self.width / scalar, self.height / scalar)


class Dimensions3(NamedTuple):
    width: float  # x-coordinate
    height: float  # y-coordinate
    depth: float  # z-coordinate

    def shrink(self, amount: float) -> Dimensions3:
        return Dimensions3(self.width - amount, self.height - amount,
                           self.depth - amount)

    def center(self) -> Dimensions3:
        return Dimensions3(self.width * .5, self.height * .5, self.depth * .5)

    # ----- Arithmetic operators -----
    def __add__(self, other: Dimensions3) -> Dimensions3:
        if isinstance(other, Dimensions3):
            return Dimensions3(self.width + other.width,
                               self.height + other.height,
                               self.depth + other.depth)
        return NotImplemented

    def __sub__(self, other: Dimensions3) -> Dimensions3:
        if isinstance(other, Dimensions3):
            return Dimensions3(self.width - other.width,
                               self.height - other.height,
                               self.depth - other.depth)
        return NotImplemented

    def __mul__(self, other: int | float | Dimensions3) -> Dimensions3:
        """
        Performs either a hadamard or scalar multiplication depending on input.
        """
        if isinstance(other, (int, float)):  # scalar multiplication
            return Dimensions3(self.width * other, self.height * other,
                               self.depth * other)
        if isinstance(other,
                      Dimensions3):  # Hadamard product (term to term)
            return Dimensions3(self.width * other.width,
                               self.height * other.height,
                               self.depth * other.depth)
        return NotImplemented

    def __rmul__(self, other: int | float) -> Dimensions3:
        return self.__mul__(other)

    def __truediv__(self, scalar: float | int) -> Dimensions3:
        if scalar == 0:
            raise ValueError("Cannot divide by zero.")
        return Dimensions3(self.width / scalar, self.height / scalar,
                           self.depth / scalar)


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

    @property
    def width(self) -> float:
        return self.max_x - self.min_x

    @property
    def height(self) -> float:
        return self.max_y - self.min_y

    @property
    def depth(self) -> float:
        return self.max_z - self.min_z

    @property
    def volume(self) -> float:
        return self.width * self.height * self.depth

    @property
    def is_non_null(self) -> bool:
        dimensions = []
        for dimension in [self.width, self.height, self.depth]:
            dimensions.append(not math.isclose(dimension, 0))
        return any(dimensions)
