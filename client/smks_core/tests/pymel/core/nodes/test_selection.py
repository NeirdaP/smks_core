# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
from pymel import core as pm

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.conftest import maya_test_scene


def test_get_selected_components(maya_test_scene):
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
