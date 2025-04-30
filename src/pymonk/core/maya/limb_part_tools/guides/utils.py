import pprint

from smks_core.src.maya.pymel_scene import get_selected_transforms
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_checks import(
    is_guide)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import(
    get_guides_matrices_recursive)


def get_selected_guides():
    return [_ for _ in get_selected_transforms() if is_guide(_)]


def print_guides_matrix_dict(asset: Asset):
    """
    Print guides matrix dict
    """
    # pprint.pprint(asset.get_guides_matrix())
    # pprint.pprint(asset.root.get_guides_matrices(recursive=True))
    pprint.pprint(get_guides_matrices_recursive(asset.root))
