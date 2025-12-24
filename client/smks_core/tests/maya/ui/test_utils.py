# ─────────────────────────────────────────────────────────────
# Standard library
import pytest

# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.ui.enums import SelectType
from smks_core.src.maya.ui.utils import set_select_type


@pytest.mark.parametrize("select_type", list(SelectType))
def test_set_select_type_sets_the_correct_type(maya_scene, select_type):
    set_select_type(select_type)
    print(cmds.selectType(q=True))

