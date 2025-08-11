def test_get_dot_product():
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


def test_get_facing_ratios():
    from smks_core.src.maya.nodes.xforms.api.vectors import get_facing_ratios
    from smks_core.src.python.maths.vectors.data_formats import Vector3
    identity_matrix = [1.0, 0.0, 0.0, 0.0,
                       0.0, 1.0, 0.0, 0.0,
                       0.0, 0.0, 1.0, 0.0,
                       0.0, 0.0, 0.0, 1.0]
    y_vector = Vector3(0, 1, 0)
    expected_facing_ratios_vector = Vector3(0, 1, 0)

    identity_ratios = get_facing_ratios(identity_matrix,y_vector)
    print(identity_ratios)
    assert(identity_ratios == expected_facing_ratios_vector)

    test_matrix = [0.7071067811865475, 0.0, -0.7071067811865476, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.7071067811865476, 0.0, 0.7071067811865475, 0.0,
                   0.0, 0.0, 0.0, 1.0]
    x_vector = Vector3(1, 0, 0)  # X axis
    test_ratios = get_facing_ratios(test_matrix, x_vector)
    print(test_ratios)
    expected = Vector3(x=0.7071067811865475, y=0.0, z=0.7071067811865476)
    assert (test_ratios == expected)