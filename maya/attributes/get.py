from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.attributes.attribute_types import MULTI_ATTRIBUTE_TYPES


def get_item_attrs(item, ignore_parents_for_multi=False, short_names=False,
                   unlocked=False, user_defined=False):
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optional 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    if pm.objExists(item) == 0:
        raise NameError(f"given item '{item}' doesn't exist")
    raw_item_attrs = pm.listAttr(item,
                                 keyable=True,
                                 multi=False,
                                 shortNames=short_names,
                                 unlocked=unlocked,
                                 userDefined=user_defined,
                                 visible=True)
    if not raw_item_attrs:
        return []
    item_attrs = []
    if ignore_parents_for_multi:
        for raw_item_attr in raw_item_attrs:
            full_name = '.'.join([item, raw_item_attr])
            parent_attr = pm.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)
    return item_attrs


def split_attr(attr):
    """
    Split Attr.

    Return a list containing single children attributes from any given
    attr example: xxx.rotate --> [xxx.rotateX, xxx.rotateY, xxx.rotateZ].
    """
    LOGGER.debug(f'attr: {attr}')

    elementary_attrs = []
    object_name = attr.split('.')[0]
    attr_type = pm.getAttr(attr, type=True)
    if attr_type in MULTI_ATTRIBUTE_TYPES:
        children_attrs = pm.listAttr(attr, c=True)[1:]
        # LOGGER.debug('children_attrs:')
        for c_attr in children_attrs:
            # LOGGER.debug('    - {}'.format(c_attr))
            e_attr = f'{object_name}.{c_attr}'
            # LOGGER.debug('e_attr: {}'.format(e_attr))
            elementary_attrs.append(e_attr)
    else:
        elementary_attrs.append(attr)
    LOGGER.debug('elementary_attrs:')
    for e_attr in elementary_attrs:
        LOGGER.debug('    - {}'.format(e_attr))
    return elementary_attrs


def get_attr_variations(item=None, attr=None, time_range=None, time_step=1):
    """
    Get Att Variations.

    function that returns the variation on an attribute's value over time_range
    by time_step (which is set to 1 by default).
    """
    if not time_range:
        LOGGER.warning('Need to specify a time_range.')
        return None

    if not time_step:
        LOGGER.warning('Need to specify a time_step.')
        return None

    if not item:
        LOGGER.warning('Need to specify an item.')
        return None

    if not attr:
        LOGGER.warning('Need to specify an attr.')
        return None

    attribute = '.'.join([item, attr])
    if not pm.objExists(attribute):
        LOGGER.warning(f'attribute {attribute} does not exist')
        return None

    min_time = time_range[0]
    max_time = time_range[1]

    scaled_min_time = int(min_time * 100)
    scaled_max_time = int(max_time * 100)

    attr_values = []
    for scaled_time in range(scaled_min_time, scaled_max_time):
        LOGGER.debug(f'scaled_time: {scaled_time}')
        time = float(scaled_time) / 100
        LOGGER.debug(f'time: {time}')
        attr_values.append(pm.getAttr(attribute, time=time))

    max_value = max(attr_values)
    min_value = min(attr_values)
    variation_delta = max_value - min_value

    print(f"within the time range {min_time} - {max_time}, attribute "
          f"{attribute} hax a max variation of {variation_delta}.")

    return variation_delta


def get_default_value(attribute, new_value):
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError("attribute '{}' doesn't exist.")
    return pm.addAttr(attribute, q=True, dv=new_value)


def get_alias_attr(attribute):
    """
    :return: Return the alias attribute if exists or return attribute itself
    :rtype: pm.Attribute
    """
    node = attribute.node()
    alias = pm.aliasAttr(attribute, q=True)
    alias_attr = attribute
    if alias:
        alias_attr = pm.Attribute(f'{node}.{alias}')
    return alias_attr


def get_inMesh_attr(source_shape):
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    :param source_shape: Maya shape node
    :return: given shape's inMesh attribute
    :rtype: pm.nt.Attribute
    """
    return source_shape.inMesh


def get_outMesh_attr(source_shape):
    """
    Return item's outMesh attribute
    Raise an error if given item has more than one shape
    """
    # item_transform = pymel_tools.get_pymel_item(item_transform)
    # source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh
