from smks_core.src.smks_utils.maths import Vector3


def test_get_facing_ratios():
    from smks_core.src.maya.core.nodes.xforms.api.vectors import get_facing_ratios

    identity_matrix = [1.0, 0.0, 0.0, 0.0,
                       0.0, 1.0, 0.0, 0.0,
                       0.0, 0.0, 1.0, 0.0,
                       0.0, 0.0, 0.0, 1.0]
    y_vector = Vector3(0, 1, 0)
    expected_facing_ratios_vector = (0, 1, 0)

    identity_ratios = get_facing_ratios(identity_matrix, y_vector)
    print(identity_ratios)
    assert(identity_ratios == expected_facing_ratios_vector)

    test_matrix = [0.7071067811865475, 0.0, -0.7071067811865476, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.7071067811865476, 0.0, 0.7071067811865475, 0.0,
                   0.0, 0.0, 0.0, 1.0]
    x_vector = Vector3(1, 0, 0)  # X axis
    test_ratios = get_facing_ratios(test_matrix, x_vector)
    print(test_ratios)
    expected = Vector3(0.7071067811865475, 0.0, 0.7071067811865476)
    assert (test_ratios == expected)
