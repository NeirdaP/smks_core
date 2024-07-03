import pytest
import maya.standalone
maya.standalone.initialize()


@pytest.fixture(scope='session')
def maya_scene():
    import maya.cmds as cmds

    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects
    cmds.spaceLocator(n='test_locator1')
    cmds.spaceLocator(n='test_locator2')
    cmds.xform(ws=True, t=(1, 1, 1))
    cmds.xform(ws=True, t=(2, 2, 2))

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


def test_get_local_normalized_vector(maya_scene):
    import pymel.core as pm
    from smks_core.maya.xforms.pymel import get_local_normalized_vector

    locator1 = pm.PyNode('test_locator1')
    locator2 = pm.PyNode('test_locator2')
    normalized_vector = get_local_normalized_vector(locator1, locator2)
    expected_vector = (0, 0, 1)
    assert normalized_vector == (0, 0, 1), \
        f'Expected vector: {expected_vector} from \'test_locator1\' & ' \
        f'\'test_locator2\', got: {normalized_vector}.'
