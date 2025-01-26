from pymel.core.nodetypes import Transform

from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.maya.nodes.xforms.api.matrices import get_left_handed_matrix
from smks_core.maya.nodes.xforms.cmds import get_world_matrix


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr


def get_left_handed_matrix_from_transform(transform: Transform):
    matrix = get_world_matrix(f'{transform}')
    return get_left_handed_matrix(matrix)
