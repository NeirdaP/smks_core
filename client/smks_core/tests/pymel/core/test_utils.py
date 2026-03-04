# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.pymel.core.utils import create_guide

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.maya.conftest import maya_scene


def test_create_guide(maya_scene):
    expected_name = 'position_guide'
    guide = create_guide(expected_name)
    assert str(guide) == expected_name


def test_create_guide_dry_creates_expected_names(maya_scene):
    guide_dry_names = create_guide('position', dry=True)
    assert 'position_guide' in guide_dry_names
    assert 'position_guide_x' in guide_dry_names
    assert 'position_guide_y' in guide_dry_names
    assert 'position_guide_z' in guide_dry_names


def test_create_guide_dry_does_not_create_guide(maya_scene):
    guide_dry_names = create_guide('position', dry=True)
    assert not cmds.ls(guide_dry_names)
