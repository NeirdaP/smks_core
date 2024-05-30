from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.pymel.get import list_virtual_instances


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
