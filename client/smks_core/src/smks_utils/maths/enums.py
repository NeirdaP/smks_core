from enum import Enum

from .vectors.data_formats import Vector3


class Axes3D(Enum):
    X = Vector3(1, 0, 0)
    Y = Vector3(0, 1, 0)
    Z = Vector3(0, 0, 1)


class Sign(Enum):
    POSITIVE = 1
    NEGATIVE = -1
