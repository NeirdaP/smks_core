from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.maya.nodes.tools import add_model_attribute


def get_auto_orient_weight_attr(attr_holder, ln, dv=0.3):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr
