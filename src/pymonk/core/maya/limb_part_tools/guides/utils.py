from smks_core.src.maya.selection.pymel import get_selected_transforms
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_checks import \
    is_guide


def get_selected_guides():
    return [_ for _ in get_selected_transforms() if is_guide(_)]
