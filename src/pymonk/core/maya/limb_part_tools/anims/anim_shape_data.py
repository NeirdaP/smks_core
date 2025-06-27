from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.nurbs import get_curve_scripts
from smks_core.src.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.dicts import print_dict


def get_anims_shape_data(limb: MayaLimb, recursive: bool=None):
    LOGGER.info(f'Getting shapes_data from limb: {limb}')
    LOGGER.info(f'{get_(1)}recursive: {recursive}')
    if recursive is None:
        recursive = False

    shapes_dict = get_curve_scripts(limb.anims)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            shapes_dict.update(get_anims_shape_data(child, recursive))

    print_dict(shapes_dict, 'shapes_dict')
    return shapes_dict


def set_anims_shape_data(limb: MayaLimb, shape_data_dict, recursive=False,
                         selection=None):
    set_items_shape_data(limb.anims, shape_data_dict)
    if recursive:
        children = get_children_limbs(limb)
        for child in children:
            set_anims_shape_data(child, shape_data_dict,
                                 recursive=recursive, selection=selection)
