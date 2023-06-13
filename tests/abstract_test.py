# Import necessary modules
import sys
import pytest

from PySide2 import QtCore, QtWidgets
if __name__ == '__main__':
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_ShareOpenGLContexts)
    qt_app = QtWidgets.QApplication(sys.argv)

import maya.standalone
maya.standalone.initialize()


@pytest.fixture(scope='session')
def maya_scene():
    import maya.cmds as cmds

    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects
    cube = cmds.polyCube()[0]
    cmds.move(5, 2, 0, cube)

    sphere = cmds.polySphere()[0]
    cmds.move(-5, 1, 0, sphere)

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)


def test_cube_exists(maya_scene):
    import maya.cmds as cmds
    print('Running test_cube_exists...')
    # Check if the cube exists in the scene
    assert cmds.objExists('pCube10'), "Cube does not exist in the Maya scene"


def test_sphere_exists(maya_scene):
    import maya.cmds as cmds

    # Check if the sphere exists in the scene
    assert cmds.objExists('pSphere1'), "Sphere does not exist in the Maya scene"


def test_cube_position(maya_scene):
    import maya.cmds as cmds

    # Check the position of the cube
    cube_pos = cmds.xform('pCube1', query=True, translation=True)
    assert cube_pos == [5, 0, 0], "Cube is not at the expected position"


def test_sphere_position(maya_scene):
    import maya.cmds as cmds

    # Check the position of the sphere
    sphere_pos = cmds.xform('pSphere1', query=True, translation=True)
    assert sphere_pos == [-5, 0, 0], "Sphere is not at the expected position"
