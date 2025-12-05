import pytest
from maya import cmds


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
