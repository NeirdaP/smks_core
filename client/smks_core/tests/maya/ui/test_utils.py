# ─────────────────────────────────────────────────────────────
# Standard library
import pytest

# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.ui.enums import SelectType
from smks_core.src.maya.ui.utils import (set_select_type,
                                         ENUM_TO_MAYA_SELECT_TYPE)


@pytest.mark.parametrize("select_type", list(SelectType))
def test_set_select_type_sets_the_correct_type(maya_test_scene,
                                               select_type: SelectType):
    set_select_type(select_type)
    actual_select_type = cmds.selectType(q=True)

    kwargs = {}
    if select_type is SelectType.ALL:
        kwargs["allObjects"] = True
    elif select_type is SelectType.NONE:
        kwargs["allObjects"] = False
    else:
        key = ENUM_TO_MAYA_SELECT_TYPE[select_type]
        kwargs[key] = True

    assert actual_select_type == cmds.selectType(q=True, **kwargs)


