from ._abstract_model_loc import AbstractModelLoc
from .static import Static
from .private import Private
# -*- coding: utf-8 -*-
import traceback
import pymel.core as pm
from smks_core.logging import LOGGER, BALISE, Indent
from pymel.internal.factories import virtualClasses
from smks_core.utils.maya import naming as maya_naming
from smks_core.rigging import naming


# -----------------------------------------------------------------------------
class ModelLoc(AbstractModelLoc, Static, Private):
    """
    Create a python object that can be fully stored into a Maya locator and
    extracted back as a model dict
    """
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def safe_model(self):
        """
        :return: dict that is contained (as a string) into self._safe_model
        :rtype: dict
        """
        return self._get_unserialized_dict('_safe_model')

    @property
    def type_model(self):
        """
        :return: dict that is contained (as a string) into self._type_model
        :rtype: dict
        """
        return self._get_unserialized_dict('_type_model')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_value(self, attr_name, attr_value, indent=0):
        """
        convert given attr_value into a storable value, and store it as a
        string dict on model locator
        """
        ind = Indent(indent)
        LOGGER.debug('{}{}'.format(ind.nt(), BALISE))

        # Get serialized dict
        serialized_key = self._get_serialized_key(attr_name)
        serialized_value = self._get_serialized_value(attr_value)
        serialized_value_type = self._get_serialized_value_type(attr_value)

        settings = {
            # 'raw': attr_value,
            'safe': serialized_value,
            'type': serialized_value_type
        }
        for key, value in settings.iteritems():
            model_name = '_{}_model'.format(key)
            unserialized_dict = self._get_unserialized_dict(model_name)

            # Check serialized key
            if not isinstance(serialized_key, basestring):
                raise TypeError(
                    'Expected a serialized_key of type {}, got {}'.format(
                        basestring, type(serialized_key)))

            if key == 'safe':
                # check serialized value
                if not isinstance(value, basestring):
                    if value is None:
                        value = 'None'
                    else:
                        raise TypeError(
                            'Expected a serialized_value of type {}, got {}'
                            .format(basestring, type(value)))

            unserialized_dict[serialized_key] = value
            self._set_unserialized_dict(
                model_name, unserialized_dict, indent=indent + 1)

        LOGGER.debug('model is now:')
        self.print_model()

        LOGGER.debug('{}{}'.format(ind.nt(), BALISE))

    def get_serialized_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: a tuple of two serialized values (safe_value, type_value)
        :rtype: tuple
        """
        ind = Indent(indent)
        LOGGER.debug('{}Getting value from key...'.format(ind.nt()))
        LOGGER.debug('{}key: {}'.format(ind.nt(1), key))

        serialized_safe_value = self._get_safe_serialized_value(key)
        LOGGER.debug('{}serialized_safe_value: {}'.format(
            ind.nt(2), serialized_safe_value))

        serialized_type_value = self._get_type_serialized_value(key)
        LOGGER.debug('{}serialized_type_value: {}'.format(
            ind.nt(3), serialized_type_value))
        return serialized_safe_value, serialized_type_value

    def get_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: typed value, similar to the value that has been stored into
        model loc through set_value() method
        :rtype: various types depending on stored value and type
        """
        ind = Indent(indent)
        LOGGER.debug('{}Getting unserialized value from key...'.format(
            ind.nt()))
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))

        unserialized_value = self._get_unserialized_value(
            self.get_serialized_value(key), indent=indent + 2)
        LOGGER.debug(
            '{}unserialized_value: {}'.format(ind.nt(4), unserialized_value))

        return unserialized_value

    def get_model(self):
        """
        :return: a tuple containing safe_model and type_model
        :rtype: tuple
        """
        return self.safe_model, self.type_model

    def print_model(self, indent=0):
        """
        Print model returned by self.get_model() method
        """
        ind = Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Printing model...')
        safe_val_data, type_data = self.get_model()
        for key, value in safe_val_data.iteritems():
            LOGGER.debug('{}\'{}\': {} ({})'.format(
                ind.nt(1), key, value, type_data.get(key)))
        LOGGER.debug(BALISE)


# -----------------------------------------------------------------------------
#  __        __          __      ___            __  ___    __        __
# |__) |  | |__) |    | /  `    |__  |  | |\ | /  `  |  | /  \ |\ | /__`
# |    \__/ |__) |___ | \__,    |    \__/ | \| \__,  |  | \__/ | \| .__/
def list_model_locs(indent=0):
    ind = Indent(indent)
    namespaces = maya_naming.list_namespaces()
    namespaces.insert(0, '')
    model_locs = []
    LOGGER.info('Listing {} namespaces...'.format(len(namespaces)))
    for namespace in namespaces:
        LOGGER.info('{}- {}'.format(ind.nt(1), namespace))
        pattern = '{}:*._safe_model'.format(namespace)
        LOGGER.info('{}pattern: {}'.format(ind.nt(2), pattern))
        eye_loc_attributes = pm.ls(pattern)
        LOGGER.info('{}eye_loc_attributes: {}'.format(
            ind.nt(3), eye_loc_attributes))

        for eye_loc_attribute in eye_loc_attributes:
            transform = eye_loc_attributes.nodeName()
            if isinstance(transform, ModelLoc):
                model_locs.append(transform)

    LOGGER.info('Found {} model_locs: {}'.format(len(model_locs), model_locs))
    return model_locs


def create_new_model_loc(model_loc_name):
    """
    Create a new ModelLoc Pymel instance using Pymel's virtualClasses
    registration methods.
    """

    try:
        LOGGER.debug("registering virtual class")
        virtualClasses.register(ModelLoc, nameRequired=False)
        # transform = mc.createNode('transform', name=model_loc_name)

        existing_model_locs = list_model_locs()
        for model_loc in existing_model_locs:
            if model_loc.core_name == model_loc_name:
                raise NameError(
                    'A Model loc named {} already exists. Creation Cancelled.'
                    .format(model_loc_name))

        pymel_transform = ModelLoc(name=model_loc_name)
        LOGGER.debug('pymel_transform: {}'.format(pymel_transform))

        LOGGER.debug('Adding Locator shape to model_loc transform...')
        locator_shape = pm.createNode(
            'locator', p=pymel_transform, n='{}Shape'.format(
                pymel_transform.nodeName()))
        LOGGER.debug('locator_shape: {}'.format(locator_shape))
        return pymel_transform

    except Exception:
        traceback.print_exc()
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
            if type(output_value) != type(value):
                raise TypeError(
                    'output type does not match input type: {}'.format(
                        detail))
            successes += 1
            LOGGER.info('{}Success!'.format(ind.nt(6)))
        except Exception as e:
            errors.append(e.message)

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
