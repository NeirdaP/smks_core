from pymel import core as pm

from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)


@undoable
def reverse_attributes(
        leader_attr, follower_attr,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Link attribute1 to follower_attr.

    such as:
        follower_attr = 1-attribute1.
    """
    for input_attribute in (leader_attr, follower_attr):
        if not pm.objExists(input_attribute):
            raise AttributeError("Given attribute ({}) does not exist".format(
                input_attribute))

    node_name = leader_attr.nodeName()
    attr_name = leader_attr.attrName()

    side = naming_convention.get_side_from_name(node_name)

    reverse = pm.createNode('reverse', name=naming_convention.compute_name(
        attr_name, item_type='reverse', side=side))

    pm.connectAttr(leader_attr, reverse.inputX)
    pm.connectAttr(reverse.outputX, follower_attr)
