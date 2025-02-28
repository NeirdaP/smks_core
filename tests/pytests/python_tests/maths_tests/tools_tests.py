

def test_reduce_key_index():
    from smks_core.src.python.maths.vectors.utils import get_dot_product
    x_vector = (1, 0, 0)
    y_vector = (0, 1, 0)
    z_vector = (0, 0, 1)
    minus_x_vector = tuple(-i for i in x_vector)
    minus_y_vector = tuple(-i for i in y_vector)
    minus_z_vector = tuple(-i for i in z_vector)
    assert get_dot_product(x_vector, y_vector) == 0
    assert get_dot_product(x_vector, z_vector) == 0
    assert get_dot_product(y_vector, z_vector) == 0
    assert get_dot_product(x_vector, x_vector) > 0
    assert get_dot_product(x_vector, minus_x_vector) < 0
    assert get_dot_product(y_vector, minus_y_vector) < 0
    assert get_dot_product(z_vector, minus_z_vector) < 0
