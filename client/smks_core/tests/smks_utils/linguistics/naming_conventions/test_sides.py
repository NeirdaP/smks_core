# ─────────────────────────────────────────────────────────────
# Standard library
import pytest

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.linguistics.naming_conventions import (
    get_mirror_side_name)

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.conftest import maya_test_scene


@pytest.mark.parametrize("side_io", [(SideName.LEFT, SideName.RIGHT),
                                     (SideName.RIGHT, SideName.LEFT),
                                     (SideName.CENTER, None)])
def test_get_mirror_side_name(maya_test_scene, side_io):
    test_side, expected_output = side_io
    mirror_side_name = get_mirror_side_name(test_side)
    assert mirror_side_name is expected_output
