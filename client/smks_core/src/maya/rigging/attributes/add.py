from pymel import core as pm

from smks_core.src.exceptions import AttributeNameError
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType


def add_scale_attributes(item, use_existing_attributes=False,
                         naming_convention=DEFAULT_NAMING_CONVENTION,
                         dry: bool=False):
    """
    Add two custom attributes to drive the X,Y and Z Scale value of given item
    such as:
    ScaleX = global_scale_attr * lineup_size_attr
    ScaleY = global_scale_attr * lineup_size_attr
    ScaleZ = global_scale_attr * lineup_size_attr
    """
    global_scale_attr_name = 'globalScale'
    lineup_size_attr_name = 'lineupSize'
    if not dry:
        try:
            global_scale_attr = add_attr(item, attr_type=MayaAttributeType.DOUBLE,
                                         ln=global_scale_attr_name,
                                         min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                global_scale_attr = pm.PyNode(f'{item}.{global_scale_attr_name}')
            else:
                raise
        try:
            lineup_size_attr = add_attr(item,
                                        attr_type=MayaAttributeType.DOUBLE,
                                        ln=lineup_size_attr_name,
                                        min_value=0.001, dv=1.0)
        except AttributeNameError:
            if use_existing_attributes:
                lineup_size_attr = pm.PyNode(f'{item}.{lineup_size_attr_name}')
            else:
                raise

    name = naming_convention.get_name(core_name='global_lineup',
                                      item_type=MayaDgType.MULT_DOUBLE_LINEAR,
                                      side=None)
    if dry:
        return name

    global_lineup_mdl = pm.createNode(MayaDgType.MULT_DOUBLE_LINEAR.value,
                                      n=name)

    pm.connectAttr(global_scale_attr, global_lineup_mdl.input1)
    pm.connectAttr(lineup_size_attr, global_lineup_mdl.input2)

    pm.setAttr(item.scale, lock=False)
    pm.connectAttr(global_lineup_mdl.output, item.scaleX)
    pm.connectAttr(global_lineup_mdl.output, item.scaleY)
    pm.connectAttr(global_lineup_mdl.output, item.scaleZ)
    pm.setAttr(item.scale, lock=True)
    lineup_size_attr.set(lock=True)
