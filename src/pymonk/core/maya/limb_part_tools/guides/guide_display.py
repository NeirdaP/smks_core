from pymel.core.nodetypes import Transform

from smks_core.src.pymonk.core.exceptions.limbs.guides import TipGuideError
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_checks import(
    is_tip_guide)


def set_follower_display(parent_tip_guide: Transform):
    """
    Define given parent_tip_guide as a follower, which means that user
    won't able to directly interact with it.
    Args:
        parent_tip_guide: parent limb's tip_guide.

    Raises:
        TipGuideError: if parent_tip_guide is not a tip_guide.
    """
    if not is_tip_guide(parent_tip_guide):
        raise TipGuideError(f'Expected a tip guide, got: '
                            f'{parent_tip_guide}')

    initial_value = parent_tip_guide.radius.get()
    parent_tip_guide.radius.set(initial_value * .5)
    for shape in parent_tip_guide.getShapes():
        shape.overrideEnabled.set(1)
        shape.overrideDisplayType.set(2)
