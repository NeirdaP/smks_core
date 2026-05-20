import pytest

import maya.standalone
from maya import cmds

maya.standalone.initialize()


@pytest.fixture(scope='function')
def maya_test_scene():
    import maya.cmds as cmds
    # Create a new Maya scene
    cmds.file(new=True, force=True)

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


@pytest.fixture(scope='function')
def test_cube():
    transform, node = cmds.polyCube()
    print(f'transform: {transform}')
    print(f'node: {node}')
    return transform


@pytest.fixture(scope='function')
def destination_test_cube():
    transform, node = cmds.polyCube()
    print(f'transform: {transform}')
    print(f'node: {node}')
    return transform


@pytest.fixture(scope='function')
def test_joints():
    jnts = []
    for point, name in (((0, 0, 0), 'center'),
                        ((-.5, -.5, -.5), 'lower'),
                        ((.5, .5, .5), 'higher')):
        cmds.select(clear=True)
        jnts.append(cmds.joint(p=point, n=name))
    return jnts
