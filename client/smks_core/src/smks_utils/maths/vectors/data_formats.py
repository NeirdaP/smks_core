from math import sqrt, hypot
from typing import Union, NamedTuple


class Vector2(NamedTuple):
    x: float
    y: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        return sqrt(self.x ** 2 + self.y ** 2)

    def scale(self, factor: Union[int, float]) -> 'Vector2':
        """Scales the vector by a given factor."""
        return Vector2(self.x * factor, self.y * factor)

    def hadamard_product(self, vector: 'Vector2') -> 'Vector2':
        return Vector2(self.x * vector.x, self.y * vector.y)

    def divide(self, divisor: Union[int, float]) -> 'Vector2':
        """Returns a new vector with its components divided by the given divisor."""
        if divisor == 0:
            raise ValueError("Cannot divide by zero.")
        return Vector2(self.x / divisor, self.y / divisor)

    def subtract_scalar(self, scalar: Union[float, int]) -> 'Vector2':
        return Vector2(self.x - scalar, self.y - scalar)

    def subtract_vector(self, vector_2: 'Vector2') -> 'Vector2':
        return Vector2(self.x - vector_2.x, self.y - vector_2.y)

    def subtract(self, value: Union[float, 'Vector2']):
        if isinstance(value, (float, int)):
            return self.subtract_scalar(value)
        elif isinstance(value, Vector2):
            return self.subtract_vector(value)
        else:
            raise TypeError(f'Unsupported type {type(value)} for subtraction')

    def add_scalar(self, scalar: Union[float, int]) -> 'Vector2':
        return Vector2(self.x + scalar, self.y + scalar)

    def add_vector(self, vector_2: 'Vector2') -> 'Vector2':
        return Vector2(self.x + vector_2.x, self.y + vector_2.y)

    def add(self, value: Union[float, int, 'Vector2']):
        if isinstance(value, (float, int)):
            return self.add_scalar(value)
        elif isinstance(value, Vector2):
            return self.add_vector(value)
        else:
            raise TypeError(f'Unsupported type {type(value)} for subtraction')


class Vector3(NamedTuple):
    x: float
    y: float
    z: float

    def magnitude(self) -> float:
        """Returns the Euclidean norm (magnitude) of the vector."""
        # return hypot(self.x, self.y, self.z)  # for numerical robustness
        return sqrt(self.x * self.x + self.y * self.y + self.z * self.z)  #fast

    def absolute(self) -> 'Vector3':
        return Vector3(abs(self.x), abs(self.y), abs(self.z))

    def scale(self, factor: Union[int, float]) -> 'Vector3':
        """Scales the vector by a given factor."""
        return Vector3(self.x * factor, self.y * factor, self.z * factor)

    def hadamard_product(self, vector: 'Vector3') -> 'Vector3':
        return Vector3(self.x * vector.x, self.y * vector.y, self.z * vector.z)

    def subtract_vector(self, vector: 'Vector3') -> 'Vector3':
        """Same as __sub__"""
        return Vector3(self.x - vector.x, self.y - vector.y, self.z - vector.z)

    def dot_product(self, vector: 'Vector3') -> float:
        return self.x * vector.x + self.y * vector.y + self.z * vector.z

    def cross_product(self, vector: 'Vector3') -> 'Vector3':
        return Vector3(self.y * vector.z - self.z * vector.y,
                       self.z * vector.x - self.x * vector.z,
                       self.x * vector.y - self.y * vector.x)

    def distance_to(self, vector: 'Vector3') -> float:
        return (vector - self).magnitude()

    def __add__(self, vector: 'Vector3') -> 'Vector3':
        return Vector3(self.x + vector.x, self.y + vector.y, self.z + vector.z)

    def __sub__(self, vector: 'Vector3') -> 'Vector3':
        return Vector3(self.x - vector.x, self.y - vector.y, self.z - vector.z)

    def __mul__(self, scalar: int | float) -> 'Vector3':
        if isinstance(scalar, (int, float)):
            return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
        return NotImplemented

    def __rmul__(self, scalar: int | float) -> 'Vector3':
        return self.__mul__(scalar)

    def __matmul__(self, vector: 'Vector3') -> float:
        return self.dot_product(vector)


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
