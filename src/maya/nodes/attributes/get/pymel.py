from typing import Optional, Any, List, Union, Dict

from maya import cmds as mc

from pymel import core as pm
from pymel.core import PyNode, Attribute
from pymel.core.nodetypes import Shape

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.checks import _check_kwargs
from smks_core.src.maya.nodes.attributes.constants import (MULTI_ATTRIBUTE_TYPES,
                                                           FORBIDDEN_ATTRIBUTE_TYPES,
                                                           FORBIDDEN_DATA_TYPES)
from smks_core.src.maya.nodes.attributes.enums import MayaAttrArg
from smks_core.src.python.object_types import check_type


def get_pymel_attribute_instance(node, attribute_name: str) -> pm.Attribute:
    """

    Args:
        node: maya node
        attribute_name: attribute name

    Returns:
        Attribute instance.

    """
    return pm.PyNode(f'{node}.{attribute_name}')


def check_attrs_dv(attr_a: pm.Attribute, attr_b: pm.Attribute):
    """
    Check if both custom attributes have identical default values.
    Args:
        attr_a:
        attr_b:

    Raises:
        ValueError: if attr_a and attr_b do not have the same default value.

    """
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if not dv_a == dv_b:
        raise ValueError(f'Expected same dv for attr_a {attr_a} and attr_b '
                         f'{attr_b}, got: {dv_a}, {dv_b}.')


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


def get_node_attrs(node: Union[str, PyNode], ignore_parents_for_multi=False,
                   short_names=False, unlocked=False,
                   user_defined=False) -> List[str]:
    """
    Get Item Attrs.

    Returns a list of given item's attributes
    Note: if optional 'ignore_parents_for_multi' argument is set to True,
    the returned list will never contain the multi attributes parent name
    (only it's children).
    """
    if not pm.objExists(node):
        raise NameError(f"given item '{node}' doesn't exist")
    raw_item_attrs = pm.listAttr(node,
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
            full_name = f'{node}.{raw_item_attr}'
            parent_attr = pm.addAttr(full_name, q=True, parent=True)
            if raw_item_attr != parent_attr:
                item_attrs.append(raw_item_attr)
    else:
        item_attrs = list(raw_item_attrs)
    return item_attrs


def get_default_value(attribute, new_value) -> Any:
    """Set Default Value."""
    if not pm.objExists(attribute):
        raise NameError(f"attribute '{attribute}' does not exist.")
    return pm.addAttr(attribute, q=True, dv=new_value)


def get_alias_attr(attribute):
    """
    Args:
        attribute:

    Returns:
        the alias attribute if exists or return attribute itself
    """
    node = attribute.node()
    alias = pm.aliasAttr(attribute, q=True)
    alias_attr = attribute
    if alias:
        alias_attr = Attribute(f'{node}.{alias}')
    return alias_attr


def get_in_mesh_attr(source_shape: Shape) -> Attribute:
    """
    Return item's inMesh attribute
    Raise an error if given item has more than one shape
    Args:
        source_shape:

    Returns:
        source_shape's inMesh attribute
    """
    return source_shape.inMesh


def get_out_mesh_attr(source_shape: Shape):
    """

    Args:
        source_shape:

    Returns:
        source_shape's outMesh attribute
    Raises:
        Exception: if given item has more than one shape
    """
    # item_transform = pymel.get_pymel_item(item_transform)
    # source_shape = shapes.get_shape(item_transform)
    return source_shape.outMesh


def get_add_attr_arg_setting(
        attr, attr_arg: MayaAttrArg, prefix: str=None,
        forbidden_attribute_types =FORBIDDEN_ATTRIBUTE_TYPES,
        forbidden_data_types=FORBIDDEN_DATA_TYPES) -> Optional[Any]:
    str_arg = attr_arg.value
    q_kwargs = {str_arg: True}
    try:
        value = pm.attributeQuery(attr.attrName(), n=attr.node(), **q_kwargs)
    except TypeError as e:
        q_kwargs['query'] = True
        try:
            value = pm.addAttr(str(attr), **q_kwargs)
        except TypeError as e2:
            value = mc.addAttr(str(attr), **q_kwargs)

    # value overrides
    if attr_arg is MayaAttrArg.PARENT:
        try:
            value_name = value.attrName(includeNode=True)
            attr_name = attr.attrName(includeNode=True)
            value = None
        except Exception as e:
            LOGGER.error(str(e))
    elif attr_arg in (MayaAttrArg.LN, MayaAttrArg.LONG_NAME) and prefix:
        value = f'{prefix}_{value}'
    elif attr_arg in (MayaAttrArg.AT, MayaAttrArg.ATTRIBUTE_TYPE):
        if value in forbidden_attribute_types:
            value = None
    elif attr_arg in (MayaAttrArg.DT, MayaAttrArg.DATA_TYPE):
        if value in forbidden_data_types:
            value = None
    return value


def get_attr_kwargs(attr: pm.Attribute, prefix: str=None) -> Dict[str, Any]:
    """
    Return the keyword arguments (kwargs) that allow to replicate given Maya
    attribute.
    Args:
        attr: original pymel attribute instance.
        prefix: optional prefix string.

    Returns:
        dict of keyword arguments dict to be used as **kwargs with Maya addAttr

    Raises:
        TypeError: if attr is not of type Attribute.
        ValueError: if both attributeType and dataType have been identified.

    """
    check_type(attr, pm.Attribute, 'attr')
    kwargs = {}
    arg_settings = [MayaAttrArg.LN, MayaAttrArg.NN, MayaAttrArg.AT,
                    MayaAttrArg.DT, MayaAttrArg.EN, MayaAttrArg.KEYABLE,
                    MayaAttrArg.HAS_MIN_VALUE, MayaAttrArg.MIN_VALUE,
                    MayaAttrArg.HAS_MAX_VALUE, MayaAttrArg.MAX_VALUE,
                    MayaAttrArg.DV, MayaAttrArg.PARENT]
    for attr_arg in arg_settings:
        value = get_add_attr_arg_setting(attr, attr_arg, prefix=prefix)
        if value is not None:
            kwargs[str(attr_arg.value)] = value
    _check_kwargs(kwargs)
    return kwargs
