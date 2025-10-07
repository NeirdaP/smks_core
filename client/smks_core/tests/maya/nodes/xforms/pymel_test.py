from smks_core.tests.maya.maya_fixtures import maya_scene


def test_get_local_normalized_vector(maya_scene):
    import pymel.core as pm
    from smks_core.src.maya.nodes.xforms.pymel import (
        get_local_normalized_vector)

    pm.spaceLocator(n='test_locator1')
    pm.spaceLocator(n='test_locator2')

    locator1 = pm.PyNode('test_locator1')
    pm.xform(locator1, ws=True, t=(1, 1, 1))

    locator2 = pm.PyNode('test_locator2')
    pm.xform(locator2, ws=True, t=(1, 1, 2))

    normalized_vector = get_local_normalized_vector(locator1, locator2)
    expected_vector = (0, 0, 1)
    assert normalized_vector == (0, 0, 1), \
        f'Expected vector: {expected_vector} from \'test_locator1\' & ' \
        f'\'test_locator2\', got: {normalized_vector}.'
