from typing import Type, Union

from maya import cmds
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.general import MayaNodeError

from smks_core.logging import LOGGER
from smks_core.maya.pymel.constants import STR_TO_PYMEL_TYPE_DICT
from smks_core.maya.pymel.virtual_instances.custom import (
    CustomPymelTransform, CustomPymelJoint)
from smks_core.python.time import measure_elapsed_time


def get_pm_types(types_constant):
    return tuple([STR_TO_PYMEL_TYPE_DICT.get(_) for _ in types_constant])


def get_virtual_instance_from_name(
        name: str,
        class_type: Union[Type[CustomPymelTransform],
        Type[CustomPymelJoint]]) -> PyNode:
    """
    Return a Pymel instance of given class_type
    Important: Only registered virtualClasses can be managed,
    therefore, this function requires to either manually register
    class_type before running it, or to be decorated by the
    pymel.register_virtual_class(class_type) decorator factory and
    given the exact same class_type.
    Args:
        name: Name of either an existing item or desired new one
        class_type: A type of pymel.CustomPymelTransform subClass

    Returns:
        Pymel Instance of given class_type
    """
    if not name or name.lower() == 'none':
        raise ValueError(f'Expected name, got: {name}.')
    try:
        # try to get a Pymel instance of an existing node first
        LOGGER.info(f'Returning an existing Pymel instance of type:'
                    f' {class_type}, with name: {name}')
        return class_type(name)
    except MayaNodeError as e:
        LOGGER.warning(f'{e}')
        # if Pymel cannot find an existing node, create a new one
        LOGGER.info(f'Returning a new Pymel instance of type: {class_type}, '
                    f'using name: {name}')
        return class_type(name=name)
    except BaseException as e:
        raise e


def list_virtual_instances(class_type: Type, id_attr: str,
                           id_attr_type: str) -> list:
    """
    Args:
        class_type: Class type to filter instances
        id_attr: private attribute that is used to identity the VirtualClass
        instances.
        id_attr_type: attribute type (usually bool)

    Returns:
        list of matching pymel instances.
    """
    attributes = cmds.ls(f'*.{id_attr}', type=id_attr_type, recursive=True)
    result = [attr.node() for attr in pm.ls(attributes)
              if isinstance(attr.node(), class_type)]
    return result


def get_virtual_instance(
        instance_name: str,
        class_type: CustomPymelTransform) -> CustomPymelTransform:
    """
    Return a Pymel instance of given class_type
    Note: This function requires to be decorated with the
    pymel.register_virtual_class(class_type) decorator given the exact
    same class_type.
    Args:
        instance_name: Name of either an existing item or desired new one.
        class_type: A type of pymel.CustomPymelTransform subClass

    Returns:
        Pymel Instance of given class_type
    """
    pymel_transform = class_type(instance_name)
    LOGGER.debug(f'pymel_transform: {pymel_transform}')
    return pymel_transform


def get_existing_virtual_instance(name: str, class_type: Type, id_attr: str,
                                  id_attr_type: str):
    """
    Args:
        name:
        class_type: registered pymel virtual instance class type
        id_attr:
        id_attr_type:

    Returns:
        existing pymel virtual instance of given class_type

    """
    if not name:
        raise NameError(f'Expected a name, got: \'{name}\'')
    if not list_virtual_instances(class_type, id_attr, id_attr_type):
        raise TypeError('No Instance in the scene.')
    if not pm.objExists(name):
        raise NameError(f'No Item named {name} could be found in the scene')
    listed_instances = pm.ls(name, type=class_type)
    if len(listed_instances) > 1:
        raise RuntimeError(f'More than one instance named {name} could be '
                           f'found.')
    return listed_instances[0]


def get_namespace(py_node):
    """
    Return item's namespace using builtin pymel method namespace()

    :return: namespace or '' if none
    :rtype: unicode
    """
    return py_node.namespace()


def get_pymel_item(item) -> PyNode:
    """
    Convert given item into a pymel instance or return item if it already is.
    Args:
        item:

    Returns:
        PyNode instance of given item, or item if it already is
    """
    if item is None:
        raise NameError('Expected a string or a Pymel item, got \'None\'')
    return pm.PyNode(item)


def get_pymel_attribute(item, attribute_name):
    """
    Return Pymel Attribute instance
    :param item: item name
    :type item: str
    :param attribute_name: attribute name
    :type attribute_name: str
    :return: Pymel Attribute instance
    :rtype: pm.Attribute
    """
    return pm.PyNode(f'{item}.{attribute_name}')


def check_pymel_types():
    """
    Count occurrences of each type present in the scene and then try to
    instantiate one of each found type.
    """
    # SNIPPET: GET COUNT FOR ALL TYPES
    all_coll = pm.ls('*')
    type_coll = list(set([x.type() for x in all_coll]))
    # counter = 0

    type_coll_count = [[len(pm.ls(type=x)), x] for x in type_coll]
    type_coll_count.sort(key=lambda x: x[0])

    for typeCount, eachType in type_coll_count:
        if typeCount > 0:
            print(('{:<5} {}'.format(typeCount, str(eachType))))

            # Try to instantiate one as a PyNode, and see if it causes a
            # warning.
            pm.PyNode(pm.ls(type=eachType)[0])


def cast_node(name):
    """
    Get a PyNode instance from given item name. return type depends on the
    original maya type of item

    :return: A PyNode instance of given item
    :rtype: pm.PyNode
    """
    return pm.PyNode(name)
