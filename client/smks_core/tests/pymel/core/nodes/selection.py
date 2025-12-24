# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
from pymel import core as pm

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.maya.conftest import maya_scene


def test_get_selected_components(maya_scene):
    from smks_core.src.pymel.core.nodes.selection import get_selected_components

    test_types = (
        '',
        '',
        '',
    )
    for _type in test_types:
        pm.createNode(_type, n='test_{}'.format(_type))
        print((type(pm.PyNode(cmds.ls(sl=True)[0]))))

    get_selected_components()
