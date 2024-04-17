import pytest

import maya.standalone

maya.standalone.initialize()

@pytest.fixture(scope='function')
def maya_scene():
    import maya.cmds as cmds
    # Create a new Maya scene
    cmds.file(new=True, force=True)

    # Set up the scene with some objects --------------------------------------
    # -------------------------------------------------------------------------

    yield

    # Clean up the scene after the tests
    cmds.file(new=True, force=True)