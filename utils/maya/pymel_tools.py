# -*- coding: utf-8 -*-
from smks_core.logging import LOGGER, Indent
import pymel.core as pm
from pymel.internal.factories import virtualClasses
from functools import wraps


# -----------------------------------------------------------------------------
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


#  __   ___  __   __   __       ___  __   __   __
# |  \ |__  /  ` /  \ |__)  /\   |  /  \ |__) /__`
# |__/ |___ \__, \__/ |  \ /~~\  |  \__/ |  \ .__/
def registrer_virtual_class(class_type):
    """
    Decorator function that helps register and unregister new Pymel Virtual
    Class
    """
    def decorate(func):

        @wraps(func)
        def inner(*args, **kwargs):
            LOGGER.info('Registering virtual class {}...'.format(class_type))
            virtualClasses.register(class_type, nameRequired=False)
            result = None
            try:
                result = func(*args, **kwargs)
            except Exception as e:
                raise e
            finally:
                LOGGER.info('Unregistering virtual class {}...'.format(
                    class_type))
                virtualClasses.unregister(class_type)
            LOGGER.debug('result {}'.format(result))
            return result

        return inner
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__

    return decorate


def get_virtual_instance_from_name(name, class_type):
    """
        Return a Pymel instance of given class_type
        Important: Only registered virtualClasses can be managed,
        therefore, this function requires to to either manually register
        class_type before running it, or to be decorated by the
        pymel_tools.registrer_virtual_class(class_type) decorator factory and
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


def list_virtual_instances(class_type, indent=0):
    """
    List virtual instances, needs to be used with registrer_virtual_class
    decorator
    :param class_type: class type inheriting from Pymel Transform
    :type class_type: pymel.core.nt.Transform
    """
    ind = Indent(indent)
    instances = []

    # List item with appropriate _transformClassID
    pattern = '*.{}'.format(class_type._transformClassID)
    LOGGER.debug('{}pattern: {}'.format(ind.nt(2), pattern))
    attribute_id_items = pm.ls(pattern, recursive=True)
    LOGGER.debug('{}Found {} attribute_id_items'.format(
        ind.nt(3), len(attribute_id_items)))

    for attribute_id_item in attribute_id_items:
        LOGGER.debug('{}- {}'.format(ind.nt(4), attribute_id_item))
        transform = attribute_id_item.node()
        LOGGER.debug('{}- transform: {} ({})'.format(
            ind.nt(5), transform, type(transform)))
        if isinstance(transform, class_type):
            instances.append(transform)

    LOGGER.info('Found {} instances: {}'.format(len(instances), instances))
    return instances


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
    pymel_tools.registrer_virtual_class(class_type) decorator given the exact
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


def get_namespace(pynode):
    """
    Return item's namespace using builtin pymel method namespace()

    :return: namespace or '' if none
    :rtype: unicode
    """
    return pynode.namespace()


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


def check_pymel_types():
    """
    Count occurences of eache type present in the scene and then try to
    instanciate one of each found type.
    """
    # SNIPPET: GET COUNT FOR ALL TYPES
    allColl = pm.ls('*')
    typeColl = list(set([x.type() for x in allColl]))
    # counter = 0

    typeCollCount = [[len(pm.ls(type=x)), x] for x in typeColl]
    typeCollCount.sort(key=lambda x: x[0])

    for typeCount, eachType in typeCollCount:
        if typeCount > 0:
            print('{:<5} {}'.format(typeCount, str(eachType)))

            # Try to instantiate one as a PyNode, and see if it causes a
            # warning.
            pm.PyNode(pm.ls(type=eachType)[0])
