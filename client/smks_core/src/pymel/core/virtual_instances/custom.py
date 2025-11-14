# Standard Libraries
from functools import wraps

# Pymel
import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint
from pymel.internal.factories import virtualClasses

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER


class CustomPymelTransform(Transform):
    """
    Custom Subclass of a Pymel Transform node.
    """

    @classmethod
    def _isVirtual(cls, obj, name):
        """
        This is the callback for determining if a Joint should become a
        "virtual" LegJoint or JawJoint, etc.
        Notice that this method is a class method, which means it gets passed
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


class CustomPymelJoint(Joint):
    """
    Custom Subclass of a Pymel Joint node.
    """

    @classmethod
    def _isVirtual(cls, obj, name):
        """
        This is the callback for determining if a Joint should become a
        "virtual" LegJoint or JawJoint, etc.
        Notice that this method is a class method, which means it gets passed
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


def register_virtual_class(class_type):
    """
    Decorator function that helps register and unregister new Pymel Virtual
    Class
    """
    def decorate(func):

        @wraps(func)
        def inner(*args, **kwargs):
            LOGGER.debug(f'Registering virtual class {class_type}...')
            virtualClasses.register(class_type, nameRequired=False)
            result = None
            try:
                result = func(*args, **kwargs)
            except Exception:
                raise
            finally:
                LOGGER.debug(f'Unregistering virtual class {class_type}...')
                virtualClasses.unregister(class_type)
            LOGGER.debug(f'result {result}')
            return result
            inner.__name__ = func.__name__
            inner.__doc__ = func.__doc__
        return inner

    return decorate
