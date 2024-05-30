from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.pymel.config import PYMEL_TYPE_DICT
from smks_core.python.time import measure_elapsed_time


def get_pm_types(types_constant):
    return tuple([PYMEL_TYPE_DICT.get(_) for _ in types_constant])


def get_virtual_instance_from_name(name, class_type):
    """
        Return a Pymel instance of given class_type
        Important: Only registered virtualClasses can be managed,
        therefore, this function requires to either manually register
        class_type before running it, or to be decorated by the
        pymel.register_virtual_class(class_type) decorator factory and
        given the exact same class_type.

        :param name: Name of either an existing item or desired new one
        :type name: str, unicode
        :param class_type: A type of pymel.CustomPymelTransform subClass
        :type class_type: subClass of pymel.CustomPymelTransform
        :return: Pymel Instance of given class_type
        :rtype: class_type
    """
    try:
        # try to get a Pymel instance of an existing node first
        return class_type(name)
    except pm.general.MayaNodeError:
        # if Pymel cannot find an existing node, create a new one
        return class_type(name=name)
    except BaseException as e:
        raise e


@measure_elapsed_time
def list_virtual_instances(class_type, node_type='transform'):
    """
    List virtual instances, needs to be used with register_virtual_class
    decorator
    :param class_type: Class type to filter instances
    :type class_type: type
    :param node_type: Node type to filter instances (default is 'transform')
    :type node_type: str
    :return: List of virtual instances
    :rtype: list
    """
    return [item for item in pm.ls(type=node_type)
            if isinstance(item, class_type)]


def get_virtual_instance(instance_name, class_type):
    """
    Return a Pymel instance of given class_type
    Note: This function requires to be decorated with the
    pymel.register_virtual_class(class_type) decorator given the exact
    same class_type.

    :param instance_name: Name of either an existing item or desired new one
    :type instance_name: str, unicode
    :param class_type: A type of pymel.CustomPymelTransform subClass
    :type class_type: subClass of pymel.CustomPymelTransform
    :return: Pymel Instance of given class_type
    :rtype: class_type
    """
    pymel_transform = class_type(instance_name)
    LOGGER.debug('pymel_transform: {}'.format(pymel_transform))
    return pymel_transform


def get_existing_virtual_instance(name, class_type):
    """

    :param name:
    :type name: str, unicode
    :param class_type: registered pymel virtual instance class type
    :type class_type: class_type
    :return: existing pymel virtual instance of given class_type
    :rtype: class_type
    """
    if not name:
        raise NameError('Expected a name, got: \'\''.format(name))
    if not list_virtual_instances(class_type):
        raise TypeError('No Instance in the scene.')
    if not pm.objExists(name):
        raise NameError(
            'No Item named {} could be found in the scene'.format(name))
    listed_instances = pm.ls(name, type=class_type)
    if len(listed_instances) > 1:
        raise RuntimeError('More than one instance named {} could be found.')
    return listed_instances[0]


def get_namespace(py_node):
    """
    Return item's namespace using builtin pymel method namespace()

    :return: namespace or '' if none
    :rtype: unicode
    """
    return py_node.namespace()


def get_pymel_item(item):
    """
    Convert given item into a pymel instance or return item if it already is
    :return: PyNode instance of given item, or item if it already is
    :rtype: pm.PyNode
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
    return pm.Attribute('{}.{}'.format(str(item), str(attribute_name)))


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
