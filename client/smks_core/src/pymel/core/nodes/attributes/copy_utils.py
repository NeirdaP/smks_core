from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.lists import compare_attribute_lists

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.constants import (
    MULTI_ATTRIBUTE_TYPES)
from smks_core.src.maya.core.nodes.attributes.get.pymel import get_node_attrs


def copy_attributes(source_item, destination_item, copy_value=False):
    """
    Copy attributes.

    From source_item to destination_item
    (and copies the value as well if argument is provided as 'True')
    """
    if pm.objExists(source_item) == 0:
        raise NameError(f"source_item '{source_item}' doesn't exist.")

    if pm.objExists(destination_item) == 0:
        return
        raise NameError(f"destination_item '{destination_item}' doesn't exist.")

    # source_attrs = pm.listAttr(source_item, ud=True, m=False)
    source_attrs = get_node_attrs(source_item)
    if not source_attrs:
        msg = f'No source_attrs found from source_item {source_item}.'
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        attr_type = pm.getAttr(source_attr_full, typ=True)

        # Attr Value
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])

        # Attr Default Value
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)

        # Attr Parent
        parent = pm.addAttr(source_attr_full, q=True, p=True)

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(destination_item, ln=source_attr, at=attr_type)
                new_attr = pm.PyNode(f'{destination_item}.{source_attr}')

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    source_sub_attrs = pm.listAttr(source_attr_full, m=True)
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = f'{source_item}.' \
                                               f'{source_sub_attr}'

                        # Sub Attr Type
                        sub_attr_type = pm.getAttr(source_sub_attr_full,
                                                   typ=True)
                        pm.addAttr(destination_item, ln=source_sub_attr,
                                   at=sub_attr_type, p=source_attr)
                        new_sub_attr = pm.PyNode(
                            f'{destination_item}.{source_sub_attr}')

            elif attr_type == 'string':
                pm.addAttr(destination_item, ln=source_attr, dt=attr_type)
                new_attr = pm.PyNode(f'{destination_item}.{source_attr}')
            else:
                RuntimeError('No attribute could be created.')

        if pm.objExists(new_attr):
            new_attr.set(cb=True, k=True)

            if copy_value:
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
                    new_attr.set(*value)
                    # pm.setAttr(
                    #     destination_attr_full, *value)
                else:
                    new_attr.set(value)

    destination_attrs = get_node_attrs(destination_item)
    compare_attribute_lists(source_attrs, destination_attrs)
