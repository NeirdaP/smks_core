from pymel import core as pm

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.pymel.virtual_instances.get import (
    list_virtual_instances)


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


def create_new_unique_virtual_instance(instance_name, class_type, id_attr,
                                       id_attr_type):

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
