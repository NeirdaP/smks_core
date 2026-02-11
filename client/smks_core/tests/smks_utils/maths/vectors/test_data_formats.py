import math
import pytest

from smks_core.src.smks_utils.maths import Vector3


# ---------- Basic construction ----------
def test_initialization():
    v = Vector3(1, 2, 3)
    assert v.x == 1
    assert v.y == 2
    assert v.z == 3


def test_immutable():
    v = Vector3(1, 2, 3)
    with pytest.raises(AttributeError):
        v.x = 10


# ---------- Magnitude & normalization ----------

def test_magnitude():
    v = Vector3(3, 4, 12)
    assert math.isclose(v.magnitude(), 13.0)


def test_normalize():
    v = Vector3(0, 3, 4)
    n = v.normalize()
    assert math.isclose(n.magnitude(), 1.0)


def test_normalize_zero_vector():
    v = Vector3(0, 0, 0)
    with pytest.raises(ValueError):
        v.normalize()


# ---------- Negation ----------
def test_negation():
    v = Vector3(1, -2, 3)
    assert -v == Vector3(-1, 2, -3)


# ---------- Addition & subtraction ----------
def test_addition():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    assert v1 + v2 == Vector3(5, 7, 9)


def test_subtraction():
    v1 = Vector3(5, 7, 9)
    v2 = Vector3(1, 2, 3)
    assert v1 - v2 == Vector3(4, 5, 6)


def test_add_invalid_type():
    v = Vector3(1, 2, 3)
    with pytest.raises(TypeError):
        v + 3


# ---------- Scalar multiplication ----------
def test_scalar_multiplication():
    v = Vector3(1, -2, 3)
    assert v * 2 == Vector3(2, -4, 6)


def test_reverse_scalar_multiplication():
    v = Vector3(1, -2, 3)
    assert 2 * v == Vector3(2, -4, 6)


# ---------- Hadamard product ----------
def test_hadamard_product():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    assert v1 * v2 == Vector3(4, 10, 18)


# ---------- Division ----------
def test_scalar_division():
    v = Vector3(2, 4, 6)
    assert v / 2 == Vector3(1, 2, 3)


def test_division_by_zero():
    v = Vector3(1, 2, 3)
    with pytest.raises(ValueError):
        v / 0


# ---------- Dot product ----------
def test_dot_product():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, -5, 6)
    assert v1 @ v2 == 12


def test_dot_product_commutative():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    assert v1 @ v2 == v2 @ v1


# ---------- Cross product ----------
def test_cross_product():
    i = Vector3(1, 0, 0)
    j = Vector3(0, 1, 0)
    k = Vector3(0, 0, 1)

    assert i ^ j == k
    assert j ^ k == i
    assert k ^ i == j


def test_cross_product_anti_commutative():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    assert v1 ^ v2 == -(v2 ^ v1)


# ---------- Algebraic properties ----------

def test_distributivity_over_addition():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    s = 3
    assert s * (v1 + v2) == s * v1 + s * v2


def test_dot_product_distributive():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    v3 = Vector3(7, 8, 9)
    assert v1 @ (v2 + v3) == (v1 @ v2) + (v1 @ v3)


def test_cross_product_orthogonality():
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    cross = v1 ^ v2

    # cross should be orthogonal to both
    assert math.isclose(cross @ v1, 0.0)
    assert math.isclose(cross @ v2, 0.0)