# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Core - Maya
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION

# ─────────────────────────────────────────────────────────────
# Core - Pymel
from smks_core.src.pymel.core.utils import create_guide

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.maya.conftest import maya_scene


def test_create_guide(maya_scene):
    expected_name = 'position_guide'
    guide = create_guide(expected_name)
    assert str(guide) == expected_name


def test_create_guide_dry_creates_expected_names(maya_scene):
    name = DEFAULT_NAMING_CONVENTION.compute_name(
            "position", item_type=RigDagType.GUIDE)
    guide_dry_names = create_guide(name, rig_dag_type=RigDagType.GUIDE,
                                   dry=True)
    assert 'position_guide' in guide_dry_names
    assert 'position_guide_x' in guide_dry_names
    assert 'position_guide_y' in guide_dry_names
    assert 'position_guide_z' in guide_dry_names


def test_create_guide_dry_does_not_create_guide(maya_scene):
    guide_dry_names = create_guide('position', dry=True)
    assert not cmds.ls(guide_dry_names)
