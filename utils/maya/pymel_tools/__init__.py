# -*- coding: utf-8 -*-
from smks_core.logging import LOGGER, Indent
import pymel.core as pm
from pymel.internal.factories import virtualClasses
from functools import wraps


#  ____        __  __      _   _____
# |  _ \ _   _|  \/  | ___| | |_   _|   _ _ __   ___  ___
# | |_) | | | | |\/| |/ _ \ |   | || | | | '_ \ / _ \/ __|
# |  __/| |_| | |  | |  __/ |   | || |_| | |_) |  __/\__ \
# |_|    \__, |_|  |_|\___|_|   |_| \__, | .__/ \___||___/
#        |___/                      |___/|_|

PYMEL_TYPE_DICT = {
    'transform': pm.nt.Transform,
    'joint': pm.nt.Joint,
    'objectSet': pm.nt.ObjectSet,
    'mesh': pm.nt.Mesh,
    'nurbsCurve': pm.nt.NurbsCurve,
    'nurbsSurface': pm.nt.NurbsSurface,
    'reference': pm.nt.Reference,
    'lattice': pm.nt.Lattice,
    'fosterParent': pm.nt.FosterParent,
    'blendShape': pm.nt.BlendShape,
    # 'DPK_bcs': pm.nt.DPK_bcs,
    'camera': pm.nt.Camera,
    'locator': pm.nt.Locator,
    'lambert': pm.nt.Lambert,
    'blinn': pm.nt.Blinn,
    'phong': pm.nt.Phong,
    # 'lambert': pm.nt.Lambert,
    'attribute': pm.Attribute,
}


def get_pm_types(types_constant):
    return tuple([PYMEL_TYPE_DICT.get(_) for _ in types_constant])


class CustomPymelTransform(pm.nt.Transform):
    """
    Custom Subclass of a Pymel Transform node.
    """

    @classmethod
    def _isVirtual(cls, obj, name):
        """
        This is the callback for determining if a Joint should become a
        "virtual" LegJoint or JawJoint, etc.
        Notice that this method is a classmethod, which means it gets passed
        the class as "cls" instead of an instance as "self".
        PyMEL code should not be used inside the callback, only API and
        maya.cmds.
        """
        # obj is either an MObject or an MDagPath, depending on whether this
        # class is a subclass of DependNode or DagNode, respectively.
        # we use MFnDependencyNode below because it works with either and we
        # only need to test attribute existence.
        fn = pm.api.MFnDependencyNode(obj)
        try:
            # NOTE: MFnDependencyNode.hasAttribute fails if the attribute does
            # not exist, so we have to try/except it.
            # the _transformClassID is stored on subclass of CustomJointBase
            return fn.hasAttribute(cls._transformClassID)
        except Exception:
            pass
        return False


class CustomPymelJoint(pm.nt.Joint):
    """
    Custom Subclass of a Pymel Joint node.
    """

    @classmethod
    def _isVirtual(cls, obj, name):
        """
        This is the callback for determining if a Joint should become a
        "virtual" LegJoint or JawJoint, etc.
        Notice that this method is a classmethod, which means it gets passed
        the class as "cls" instead of an instance as "self".
        PyMEL code should not be used inside the callback, only API and
        maya.cmds.
        """
        # obj is either an MObject or an MDagPath, depending on whether this
        # class is a subclass of DependNode or DagNode, respectively.
        # we use MFnDependencyNode below because it works with either and we
        # only need to test attribute existence.
        fn = pm.api.MFnDependencyNode(obj)
        try:
            # NOTE: MFnDependencyNode.hasAttribute fails if the attribute does
            # not exist, so we have to try/except it.
            # the _transformClassID is stored on subclass of CustomJointBase
            return fn.hasAttribute(cls._jointClassID)
        except Exception:
            pass
        return False

# virtualClasses.register(CustomPymelTransform, nameRequired=False)

#  __   ___  __   __   __       ___  __   __   __
# |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
# |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
def register_virtual_class(class_type):
    """
    Decorator function that helps register and unregister new Pymel Virtual
    Class
    """
    def decorate(func):

        @wraps(func)
        def inner(*args, **kwargs):
            LOGGER.debug('Registering virtual class {}...'.format(class_type))
            virtualClasses.register(class_type, nameRequired=False)
            result = None
            try:
                result = func(*args, **kwargs)
            except Exception as e:
                raise e
            finally:
                LOGGER.debug('Unregistering virtual class {}...'.format(
                    class_type))
                virtualClasses.unregister(class_type)
            LOGGER.debug('result {}'.format(result))
            return result
            inner.__name__ = func.__name__
            inner.__doc__ = func.__doc__
        return inner

    return decorate


def get_virtual_instance_from_name(name, class_type):
    """
        Return a Pymel instance of given class_type
        Important: Only registered virtualClasses can be managed,
        therefore, this function requires to either manually register
        class_type before running it, or to be decorated by the
        pymel_tools.register_virtual_class(class_type) decorator factory and
        given the exact same class_type.

        :param name: Name of either an existing item or desired new one
        :type name: str, unicode
        :param class_type: A type of pymel_tools.CustomPymelTransform subClass
        :type class_type: subClass of pymel_tools.CustomPymelTransform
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


def list_virtual_instances(class_type, node_type='transform', indent=0):
    """
    List virtual instances, needs to be used with register_virtual_class
    decorator
    :param class_type:
    :type class_type:
    :param node_type: class type inheriting from Pymel Transform
    :type node_type: pymel.core.nt.Transform
    :param indent:
    :type indent:
    :return:
    :rtype:
    """
    ind = Indent(indent)
    # instances = []
    #
    # # List item with appropriate _transformClassID
    # pattern = '*.{}'.format(class_type._transformClassID)
    # LOGGER.debug('{}pattern: {}'.format(ind.nt(2), pattern))
    # attribute_id_items = pm.ls(pattern, recursive=True)
    # LOGGER.debug('{}Found {} attribute_id_items'.format(
    #     ind.nt(3), len(attribute_id_items)))
    #
    # for attribute_id_item in attribute_id_items:
    #     LOGGER.debug('{}- {}'.format(ind.nt(4), attribute_id_item))
    #     transform = attribute_id_item.node()
    #     LOGGER.debug('{}- transform: {} ({})'.format(
    #         ind.nt(5), transform, type(transform)))
    #     if isinstance(transform, class_type):
    #         instances.append(transform)

    virtual_instances = []
    for item in pm.ls(type=node_type):
        if isinstance(item, class_type):
            virtual_instances.append(item)

    LOGGER.info('Found {} instances: {}'.format(len(virtual_instances),
                                                virtual_instances))
    return virtual_instances


def create_new_virtual_instance(instance_name, class_type):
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


def get_virtual_instance(instance_name, class_type):
    """
    Return a Pymel instance of given class_type
    Note: This function requires to be decorated with the
    pymel_tools.register_virtual_class(class_type) decorator given the exact
    same class_type.

    :param instance_name: Name of either an existing item or desired new one
    :type instance_name: str, unicode
    :param class_type: A type of pymel_tools.CustomPymelTransform subClass
    :type class_type: subClass of pymel_tools.CustomPymelTransform
    :return: Pymel Instance of given class_type
    :rtype: class_type
    """
    pymel_transform = class_type(instance_name)
    LOGGER.debug('pymel_transform: {}'.format(pymel_transform))
    return pymel_transform


def create_new_unique_virtual_instance(instance_name, class_type):

    # List already existing virtual_instances of the same class_type
    virtual_instances = list_virtual_instances(class_type=class_type)

    # Compare existing virtual_instances nodeName attribute with instance name
    for virtual_instance in virtual_instances:
        LOGGER.debug('nodeName: {}'.format(virtual_instance.nodeName()))
        LOGGER.debug('instance_name: {}'.format(instance_name))
        if virtual_instance.nodeName() == instance_name:
            # Raise a NameError if True
            raise NameError(
                'A virtual instance named {} already exists. '
                'Creation Cancelled.'.format(instance_name))

    # If no Exception has been risen, create a new virtual instance
    return create_new_virtual_instance(instance_name, class_type)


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


#  __        __          __      ___            __  ___    __        __
# |__) |  | |__) |    | /  `    |__  |  | |\ | /  `  |  | /  \ |\ | /__`
# |    \__/ |__) |___ | \__,    |    \__/ | \| \__,  |  | \__/ | \| .__/
def cast_node(name):
    """
    Get a PyNode instance from given item name. return type depends on the
    original maya type of item

    :return: A PyNode instance of given item
    :rtype: pm.PyNode
    """
    return pm.PyNode(name)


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
    try:
        return pm.PyNode(item)
    except Exception as e:
        # LOGGER.warning(e)
        raise e
        # return item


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
