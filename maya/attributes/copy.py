from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.attributes.attribute_types import MULTI_ATTRIBUTE_TYPES
from smks_core.maya.attributes.get import get_item_attrs
from smks_core.python import list_tools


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
    source_attrs = get_item_attrs(source_item)
    if not source_attrs:
        msg = f'No source_attrs found from source_item {source_item}.'
        LOGGER.error(msg)
        raise RuntimeError(msg)

    # output = None
    for source_attr in source_attrs:
        LOGGER.debug("")
        LOGGER.debug(f"source_attr: {source_attr}")

        source_attr_full = '.'.join([source_item, source_attr])
        # Attr Type
        LOGGER.debug("Querying attribute type...")
        attr_type = pm.getAttr(source_attr_full, typ=True)
        LOGGER.debug(f"attr_type: {attr_type}")

        # Attr Value
        LOGGER.debug("Querying attribute value...")
        tmp_value = pm.getAttr(source_attr_full)
        value = tmp_value
        if attr_type in MULTI_ATTRIBUTE_TYPES:
            if isinstance(tmp_value, list):
                value = tuple(tmp_value[0])
        LOGGER.debug(f"value: {value}")

        # Attr Default Value
        LOGGER.debug("Querying default value...")
        default_value = pm.addAttr(source_attr_full, q=True, dv=True)
        LOGGER.debug(f"default_value: {default_value}")

        # Attr Parent
        LOGGER.debug("Querying parent...")
        parent = pm.addAttr(source_attr_full, q=True, p=True)
        LOGGER.debug(f"parent: {parent}")

        LOGGER.debug("Adding:")
        LOGGER.debug(f"attribute name: {source_attr}")
        LOGGER.debug(f"type: {attr_type}")
        LOGGER.debug(f"on item: {destination_item}")

        new_attr = None
        if parent == source_attr:
            if attr_type != 'string':
                pm.addAttr(destination_item, ln=source_attr, at=attr_type)
                new_attr = pm.PyNode(f'{destination_item}.{source_attr}')

                if attr_type in MULTI_ATTRIBUTE_TYPES:
                    LOGGER.debug(f"[!] : source_attr_full '{source_attr_full}' "
                                 f"is a multi attribute. Querying children...")
                    source_sub_attrs = pm.listAttr(source_attr_full, m=True)
                    if source_sub_attrs[0] == source_attr:
                        source_sub_attrs.pop(0)

                    for source_sub_attr in source_sub_attrs:
                        source_sub_attr_full = f'{source_item}.' \
                                               f'{source_sub_attr}'

                        # Sub Attr Type
                        LOGGER.debug("Querying sub attribute type...")
                        sub_attr_type = pm.getAttr(source_sub_attr_full,
                                                   typ=True)
                        LOGGER.debug(f"sub_attr_type: {sub_attr_type}")

                        LOGGER.debug("Adding:")
                        LOGGER.debug(f"attribute name: {source_sub_attr}")
                        LOGGER.debug(f"type: {sub_attr_type}")
                        LOGGER.debug(f"on item: {destination_item}")

                        LOGGER.debug(f"with parent: {source_attr}")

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
            LOGGER.debug(f"Added new attr: {new_attr}")
            new_attr.set(cb=True, k=True)

            if copy_value:
                LOGGER.debug(f"Copying value {value} on attr of type "
                             f"'{attr_type}'...")
                if attr_type == 'string':
                    new_attr.set(value, type='string')
                elif attr_type in MULTI_ATTRIBUTE_TYPES:
                    new_attr.set(*value)
                    # pm.setAttr(
                    #     destination_attr_full, *value)
                else:
                    new_attr.set(value)

    destination_attrs = get_item_attrs(destination_item)
    list_tools.compare_attribute_lists(source_attrs, destination_attrs)
