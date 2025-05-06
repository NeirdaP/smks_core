import pprint

from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.xforms import \
    get_guides_matrices_recursive


def print_guides_matrix_dict(asset: Asset):
    """
    Print guides matrix dict
    """
    # pprint.pprint(asset.get_guides_matrix())
    # pprint.pprint(asset.root.get_guides_matrices(recursive=True))
    pprint.pprint(get_guides_matrices_recursive(asset.root))
