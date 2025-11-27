# Standard Libraries
from typing import Type

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.general import MayaNodeError, PyNode

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Local Relative Imports
from .constants import STR_TO_PYMEL_TYPE_DICT
from .custom import CustomPymelTransform, CustomPymelJoint


def get_pm_types(types_constant):
    return tuple([STR_TO_PYMEL_TYPE_DICT.get(_) for _ in types_constant])


def get_virtual_instance_from_name(
        name: str,
        class_type: Type[CustomPymelTransform] | Type[CustomPymelJoint]) \
        -> CustomPymelTransform:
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
        check_type(name, str, 'name')
        # try to get a Pymel instance of an existing node first
        return class_type(name)
    except MayaNodeError as e:
        print(f'Warning: {e}')
        # if Pymel cannot find an existing node, create a new one
        cmds.select(clear=True)  # clear selection to avoid unwanted parenting
        return class_type(name=name)
    except BaseException:
        raise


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
    attributes = cmds.ls(f'*.{id_attr}', type=id_attr_type,
                         recursive=True)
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
    return class_type(instance_name)


def get_existing_virtual_instance(name: str,
                                  class_type: Type,
                                  id_attr: str,
                                  id_attr_type: str) -> PyNode:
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


def get_namespace(py_node: PyNode) -> str:
    """
    Args:
        py_node: PyNode instance.

    Returns:
        item's namespace using builtin pymel method namespace() or '' if none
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
    return PyNode(item)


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
            PyNode(pm.ls(type=eachType)[0])


def cast_node(name: str) -> PyNode:
    """
    Get a PyNode instance from given item name. return type depends on the
    original maya type of item
    Args:
        name:

    Returns:
        A PyNode instance of given item
    """
    return PyNode(name)


def create_new_virtual_instance(instance_name: str, class_type: Type):
    """
    Create a new Pymel virtual instance using Pymel's virtualClasses
    registration methods.
    """

    pymel_transform = class_type(name=instance_name)
    LOGGER.debug('pymel_transform: {}'.format(pymel_transform))

    LOGGER.debug('Adding Locator shape to model_loc transform...')
    locator_shape = pm.createNode(
        'locator', p=pymel_transform, n='{}Shape'.format(
            pymel_transform.nodeName()))
    LOGGER.debug('locator_shape: {}'.format(locator_shape))
    return pymel_transform


def create_new_unique_virtual_instance(instance_name: str, class_type: Type,
                                       id_attr: str,
                                       id_attr_type: str):

    # List already existing virtual_instances of the same class_type
    virtual_instances = list_virtual_instances(class_type, id_attr,
                                               id_attr_type)

    # Compare existing virtual_instances nodeName attribute with instance name
    for virtual_instance in virtual_instances:
        LOGGER.debug(f'nodeName: {virtual_instance.nodeName()}')
        LOGGER.debug(f'instance_name: {instance_name}')
        if virtual_instance.nodeName() == instance_name:
            # Raise a NameError if True
            raise NameError(f'A virtual instance named {instance_name} '
                            f'already exists. Creation Cancelled.')

    # If no Exception has been risen, create a new virtual instance
    return create_new_virtual_instance(instance_name, class_type)
