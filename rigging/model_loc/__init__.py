# -*- coding: utf-8 -*-
import traceback
import pymel.core as pm
from ._main import ModelLoc
from smks_core.logging import LOGGER, BALISE, Indent
from pymel.internal.factories import virtualClasses
from smks_core.utils.maya import naming as maya_naming
from smks_core.rigging import naming


# -----------------------------------------------------------------------------
#  __        __          __      ___            __  ___    __        __
# |__) |  | |__) |    | /  `    |__  |  | |\ | /  `  |  | /  \ |\ | /__`
# |    \__/ |__) |___ | \__,    |    \__/ | \| \__,  |  | \__/ | \| .__/
def list_virtual_instances(class_type, attribute_id, indent=0):

    try:
        LOGGER.debug("registering virtual class")
        virtualClasses.register(class_type, nameRequired=False)
        ind = Indent(indent)
        namespaces = maya_naming.list_namespaces()
        namespaces.insert(0, '')
        instances = []

        LOGGER.debug('Listing {} namespaces...'.format(len(namespaces)))
        for namespace in namespaces:
            LOGGER.debug('{}- {}'.format(ind.nt(1), namespace))

            # List item with attribute_id
            pattern = '{}:*.{}'.format(namespace, attribute_id)
            LOGGER.debug('{}pattern: {}'.format(ind.nt(2), pattern))
            attribute_id_items = pm.ls(pattern)
            LOGGER.debug('{}Found {} attribute_id_items'.format(
                ind.nt(3), len(attribute_id_items)))

            for attribute_id_item in attribute_id_items:
                LOGGER.debug('{}- {}'.format(ind.nt(4), attribute_id_item))
                transform = attribute_id_item.node()
                LOGGER.debug('{}- transform: {} ({})'.format(
                    ind.nt(5), transform, type(transform)))
                if isinstance(transform, class_type):
                    instances.append(transform)

        LOGGER.info(
            'Found {} instances: {}'.format(len(instances), instances))
        return instances
    except Exception:
        traceback.print_exc()
        raise
    finally:
        LOGGER.debug("unregistering virtual class")
        virtualClasses.unregister(class_type)


def create_new_model_loc(model_loc_name, class_type=ModelLoc):
    """
    Create a new ModelLoc Pymel instance using Pymel's virtualClasses
    registration methods.
    """
    # existing_model_locs = list_model_locs()
    existing_model_locs = list_virtual_instances(
        class_type=class_type, attribute_id='model_loc')
    for model_loc in existing_model_locs:
        LOGGER.debug('nodeName: {}'.format(model_loc.nodeName()))
        LOGGER.debug('model_loc_name: {}'.format(model_loc_name))
        if model_loc.nodeName() == model_loc_name:
            raise NameError(
                'A Model loc named {} already exists. Creation Cancelled.'
                .format(model_loc_name))

    try:
        LOGGER.debug("registering virtual class")
        virtualClasses.register(class_type, nameRequired=False)
        # transform = mc.createNode('transform', name=model_loc_name)

        pymel_transform = class_type(name=model_loc_name)
        LOGGER.debug('pymel_transform: {}'.format(pymel_transform))

        LOGGER.debug('Adding Locator shape to model_loc transform...')
        locator_shape = pm.createNode(
            'locator', p=pymel_transform, n='{}Shape'.format(
                pymel_transform.nodeName()))
        LOGGER.debug('locator_shape: {}'.format(locator_shape))
        return pymel_transform

    except Exception:
        traceback.print_exc()
        raise
    finally:
        LOGGER.debug("unregistering virtual class")
        virtualClasses.unregister(ModelLoc)


def test():
    """
    Test data set and get methods on ModelLoc
    """
    ind = Indent(0)
    LOGGER.info(BALISE)
    successes = 0
    errors = []
    LOGGER.info('Creating model_loc...')
    model_loc = create_new_model_loc('test_loc')
    LOGGER.info('{}model_loc: {}'.format(ind.nt(), model_loc))

    test_pymel_instance = pm.createNode(
        'transform', name='my_test_pymel_instance')

    test_values = {
        'int_tuple': (1, 0, 1),
        'int_list': [1, 1, 1],
        'name_str': 'my_node_name',
        'naming_convention': naming.DEFAULT_NAMING_CONVENTION,
        'pymel_instance': test_pymel_instance,
    }

    LOGGER.info('{}Starting test values...'.format(ind.nt(2)))
    for key, value in test_values.iteritems():
        try:

            LOGGER.info('{}Setting test value: {}: {})'.format(
                ind.nt(3), key, value))
            LOGGER.info('{}key: {} ({})'.format(ind.nt(4), key, type(key)))
            LOGGER.info('{}value: {} ({})'.format(
                ind.nt(4), value, type(value)))

            model_loc.set_value(key, value)

            LOGGER.debug('{}model_loc.safe_model: {}'.format(
                ind.nt(4), model_loc.safe_model))
            LOGGER.info('{}Getting test value back...'.format(ind.nt(3)))
            output_value = model_loc.get_value(key, indent=4)
            LOGGER.info('{}Comparing value with output_value...'.format(
                ind.nt(4)))
            LOGGER.info('{}value: {} ({})'.format(
                ind.nt(5), value, type(value)))
            LOGGER.info('{}output_value: {} ({})'.format(
                ind.nt(5), output_value, type(output_value)))
            detail = (
                'value: {} ({}), output_value: {} ({})'.format(
                    value, type(value), output_value, type(output_value)),
            )
            if output_value != value:
                raise ValueError(
                    'output_value does not match input value: {}'.format(
                        detail))
            if not isinstance(output_value, type(value)):
                raise TypeError(
                    'output type does not match input type: {}'.format(
                        detail))
            successes += 1
            LOGGER.info('{}Success!'.format(ind.nt(6)))
        except Exception as e:
            errors.append(e)

    LOGGER.info('Deleting model_loc: {}...'.format(model_loc))
    LOGGER.info(BALISE)
    LOGGER.info('successes: {}/{}'.format(successes, len(test_values)))
    if not errors:
        LOGGER.info('Test Ended without any error! :)')
    else:
        LOGGER.error('Test Ended with {} errors'.format(len(errors)))
        for error in errors:
            LOGGER.error('{}- {}'.format(ind.nt(1), error))
    pm.delete(model_loc)
    LOGGER.info(BALISE)
