# -*- coding: utf-8 -*-
# import traceback
import pymel.core as pm

from ._main import ModelLoc

from smks_core.logging import LOGGER, BALISE, Indent


from smks_core.maya.pymel_tools import (list_virtual_instances,
                                        register_virtual_class,
                                        create_new_unique_virtual_instance)
from ...naming_conventions import DEFAULT_NAMING_CONVENTION


#  __        __          __      ___            __  ___    __        __
# |__) |  | |__) |    | /  `    |__  |  | |\ | /  `  |  | /  \ |\ | /__`
# |    \__/ |__) |___ | \__,    |    \__/ | \| \__,  |  | \__/ | \| .__/
@register_virtual_class(ModelLoc)
def list_model_locs():
    """
    List all existing instances of ModelLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of ModelLoc in the scene.
    :rtype: list
    """
    return list_virtual_instances(ModelLoc)


@register_virtual_class(ModelLoc)
def create_new_model_loc(name):
    """
    Create a new ModelLoc Pymel instance using
    create_new_unique_virtual_instance() function.
    This function needs to be decorated with register_virtual_class decorator.
    :return: new ModelLoc instance
    :rtype: ModelLoc
    """
    return create_new_unique_virtual_instance(name, ModelLoc)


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
        'naming_convention': DEFAULT_NAMING_CONVENTION,
        'pymel_instance': test_pymel_instance,
    }

    LOGGER.info('{}Starting test values...'.format(ind.nt(2)))
    for key, value in test_values.items():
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
