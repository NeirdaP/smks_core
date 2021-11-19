# -*- coding: utf-8 -*-
import ast
import traceback
import json
import pymel.core as pm
from smks_core.utils.maya import pymel_tools
from smks_core.utils.python import logging_tools
from smks_core.utils.python import dict_tools
from pymel.internal.factories import virtualClasses
from smks_core.rigging.naming_conventions import supamonks
from smks_core.rigging import naming

LOGGER = logging_tools.get_smks_core_logger()
BALISE = '=' * 80


# -----------------------------------------------------------------------------
class AbstractModelLoc(pymel_tools.CustomPymelTransform):
    """
    Class that holds model specific attributes defined through Pymel specific
    _postCreateVirtual method.
    """
    _transformClassID = 'model_loc'
    _registered_models = [
        '_{}_model'.format(_) for _ in ('raw', 'safe', 'type')]

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, newNode, **kwargs):
        newNode.addAttr(cls._transformClassID)
        for attr_name in cls._registered_models:
            newNode.addAttr(attr_name, dataType="string")
            newNode.attr(attr_name).set('{}')


# -----------------------------------------------------------------------------
class Static(object):
    @staticmethod
    def _get_value_as_safe_value(val, indent=0):
        """
        Convert given val into a safely storable as string value
        :param val: input value (any type)
        :parem indent: Allow the indentation of any logging message for clarity
        :return: value representation as a serialisable string
        """
        ind = logging_tools.Indent(indent)
        LOGGER.debug('Getting val as safe value...')
        LOGGER.debug('{}val: {}'.format(ind.nt(1), val))
        if val is None:
            return None

        if isinstance(val, basestring):
            LOGGER.info(
                '{}val is a subtype of basestring hence already safe'
                .format(ind.nt(2)))
            return val

        safe_val = None
        while safe_val is None:
            try:
                LOGGER.info(
                    '{}Trying serialization through json.dumps...'.format(
                        ind.nt(2)))
                safe_val = json.dumps(val)
                break
            except TypeError as e:
                LOGGER.error('{}{}'.format(ind.nt(3), e))
            try:
                LOGGER.info(
                    '{}Trying to get name() method from val...'.format(
                        ind.nt(2)))
                safe_val = val.name()
                break
            except (AttributeError, TypeError) as e:
                LOGGER.error('{}{}'.format(ind.nt(3), e))
            try:
                LOGGER.info(
                    '{}Trying to get name attribute from val...'.format(
                        ind.nt(2)))
                safe_val = val.name
                break
            except AttributeError as e:
                LOGGER.error('{}{}'.format(ind.nt(3), e))
            break
        else:
            raise ValueError('Unable to get safe_value from val: {}'.format(
                val, type(val)))

        if safe_val is None:
            raise RuntimeError(
                'Unable to determine a safe_val from val {} (type: {})'.format(
                    val, type(val)))

        LOGGER.info('Returning safe_val: {} ({})'.format(
            safe_val, type(safe_val)))
        return safe_val

    @staticmethod
    def _get_value_type_as_string(input_value, indent=0):
        """
        Get type from value
        :return: string type from given value
        :rtype: str
        """
        ind = logging_tools.Indent(indent)
        LOGGER.debug('{}Getting input_value type...'.format(ind.nt()))
        LOGGER.debug('{}input_value: {} ({})'.format(
            ind.nt(1), input_value, type(input_value)))

        entry_types = {
            str: 'str',
            unicode: 'str',
            float: 'float',
            tuple: 'tuple',
            list: 'list',
            bool: 'bool',
        }
        LOGGER.debug('{}entry_types:'.format(ind.nt(1)))
        for key, value in entry_types.iteritems():
            LOGGER.debug('{}- {}: {}'.format(ind.nt(2), key, value))

        # Catch naming convention instance
        convention_name_dict = naming.get_convention_name_dict()
        LOGGER.debug('{}convention_name_dict:'.format(ind.nt(1)))
        for key, value in convention_name_dict.iteritems():
            LOGGER.debug('{}{}: {}'.format(ind.nt(2), key, value))

        if input_value in convention_name_dict.keys():
            return convention_name_dict.get(input_value)

        vtype = type(input_value)
        type_as_string = None
        LOGGER.debug('{}vtype: {}'.format(ind.nt(1), vtype))
        if input_value is None:
            LOGGER.debug('{}value is {}'.format(ind.nt(2), input_value))
            type_as_string = 'None'
        elif vtype in convention_name_dict.keys():
            LOGGER.debug('{}vtype is convention_name_dict'.format(ind.nt(2)))
            type_as_string = convention_name_dict.get(vtype)
        elif vtype in entry_types.keys():
            LOGGER.debug('{}vtype is in entry_types'.format(
                ind.nt(2), entry_types))
            type_as_string = entry_types.get(vtype)
        else:
            LOGGER.debug('{}vtype is of an unrecognized type: {}'.format(
                ind.nt(2), vtype))
            LOGGER.debug('{}Assuming input_value is of Pymel type.'.format(
                ind.nt(2)))
            type_as_string = input_value.type()

        LOGGER.debug('{}type_as_string: {} ({})'.format(
            ind.nt(3), type_as_string, type(type_as_string)))

        if not isinstance(type_as_string, basestring):
            raise TypeError(
                'Function should always return a sublass of basestring, got: '
                '{}'.format(type(type_as_string)))
        return type_as_string

    @staticmethod
    def _get_pymel_instance(input_value, real_type, ns='', indent=0):
        ind = logging_tools.Indent(indent)
        LOGGER.debug('{}returning Pymel Instance from {}...'.format(
            ind.nt(2), real_type))
        valid_pymel_instance = None
        for val in (input_value, ns + input_value):
            LOGGER.debug('val: {} ({})'.format(val, type(val)))
            try:
                valid_pymel_instance = pm.PyNode(val)
                LOGGER.debug('valid_pymel_instance: {}'.format(
                    valid_pymel_instance))
            except (pm.MayaNodeError, pm.MayaAttributeError) as e:
                LOGGER.error(
                    'Failed to cast a Pymel Instance from {}'.format(val))
                LOGGER.warning(e.message)

        if valid_pymel_instance is None:
            LOGGER.error(
                'Unable to return a valid pymel instance from: {} (ns: {})'
                .format(input_value, ns))
        return valid_pymel_instance

    @classmethod
    def _get_typed_value(cls, input_value, type_name, ns='', indent=0):
        """
        :param input_value: safe value representation (string, unicode)
        :param type_name: safe type representation (string, unicode)
        :return: typed value according to both input_value and type_name args
        :rtype: various types depending on type name
        """
        ind = logging_tools.Indent(indent)

        LOGGER.debug(BALISE)
        LOGGER.debug('{}Getting typed_value...'.format(ind.nt()))
        LOGGER.debug('{}input_value: {} ({})'.format(
            ind.nt(1), input_value, type(input_value)))
        LOGGER.debug('{}type_name: {} ({})'.format(
            ind.nt(1), type_name, type(type_name)))

        iterable_types = {
            'tuple': tuple,
            'list': list,
        }
        standard_types = {
            'str': str,
            'float': float,
            'bool': bool,
        }

        pymel_types = {
            'double': pm.Attribute,
            'attribute': pm.Attribute,
            'transform': pm.PyNode,
            'transform': pm.nt.Transform,
            'joint': pm.nt.Joint
        }

        # naming_convention_types = naming.get_convention_type_dict()
        naming_convention_types = {
            'Supamonks': supamonks.Supamonks,
        }
        LOGGER.debug('{}naming_convention_types:'.format(ind.nt(1)))
        for key, value in naming_convention_types.iteritems():
            LOGGER.debug('{}- key: {}'.format(ind.nt(2), key))
            LOGGER.debug('{} value: {}'.format(ind.nt(3), value))

        all_types = {}
        all_types.update(standard_types)
        all_types.update(iterable_types)
        all_types.update(pymel_types)
        all_types.update(naming_convention_types)

        LOGGER.debug('{}Getting real_type from type_name \'{}\'...'.format(
            ind.nt(1), type_name))
        real_type = all_types.get(type_name)
        LOGGER.debug('{}real_type: {}'.format(ind.nt(2), real_type))

        LOGGER.debug('{}Returning typed_value from real_type...'.format(
            ind.nt(3)))
        if real_type is None:
            LOGGER.debug('{}Returning None.'.format(ind.nt(4)))
            return None
        elif real_type in iterable_types.values():
            evaluated_value = ast.literal_eval(input_value)
            LOGGER.debug(
                '{}Returning evaluated_value of iterable type {} ({}).'.format(
                    ind.nt(4), real_type, type(real_type)))
            LOGGER.debug('{}evaluated_value: {}'.format(
                ind.nt(5), evaluated_value))
            return evaluated_value
        elif real_type in naming_convention_types.values():
            LOGGER.debug(
                '{}real_type is in naming_convention_types.values()'.format(
                    ind.nt(4)))
            return real_type()
        elif real_type:
            LOGGER.debug('{}Returning Standard Instance of {} ({})'.format(
                ind.nt(4), real_type, type(real_type)))
            # return_value = json.loads(value)
            return real_type(input_value)
        elif real_type in pymel_types.values():
            LOGGER.debug(
                '{}real_type is in pymel_instances.values()!'.format(
                    ind.nt(4), real_type))
            LOGGER.debug('{}-> Returning pymel_instance...'.format(
                ind.nt(5)))
            return cls._get_pymel_instance(
                input_value, real_type, ns=ns, indent=3)

        raise RuntimeError(
            'Unable to determine any correct output from value {}'.format(
                value))

    @staticmethod
    def _get_value_from_dict(attr_name, buffer_dict, indent=0):
        """
        Return queried value from buffer dict if key exists or raise an error.
        :return: value associated with given key 'attr_name' from buffer_dict
        :rtype: Various
        """
        ind = logging_tools.Indent(indent)
        if not isinstance(buffer_dict, dict):
            raise TypeError(
                'Expected a buffer_dict of type dict, got {}'.format(
                    type(buffer_dict)))
        if attr_name not in buffer_dict.keys():
            raise KeyError('attr_name {} is not in buffer_dict.keys().'.format(
                attr_name))
        model_attr_value = buffer_dict.get(attr_name)
        LOGGER.debug('{}model_attr_value: {}'.format(
            ind.nt(3), model_attr_value))
        LOGGER.debug(BALISE)
        return model_attr_value

    @staticmethod
    def _dict_as_string(input_dict):
        """
        :param input_dict: python dict to convert into a string (unicode)
        :return: unicode representation of given input_dict
        :rtype: unicode
        """
        output_string = dict_tools.dict_as_string(input_dict)
        LOGGER.debug('output_string: {}'.format(output_string))
        return output_string

    @staticmethod
    def _string_as_dict(input_string):
        """
        :param input_string: python string to convert into a dict
        :return: dict interpretation of given input_string
        :rtype: dict
        """
        output_dict = dict_tools.string_as_dict(input_string)
        LOGGER.debug('output_dict: {}'.format(output_dict))
        return output_dict


# -----------------------------------------------------------------------------
class Private(object):
    """
    Private methods holder class
    """
    @classmethod
    def _check_model_attr_name(cls, model_attr_name):
        """
        Raise an error if given model attribute name is not part of the
        registered model names
        """
        if model_attr_name not in cls._registered_models:
            raise NameError(
                'Given model_attr_name \'{}\' is not a valid sub model name '
                '({})'.format(model_attr_name, cls._registered_models))

    def _get_safe_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: value associated with given key in safe_model dict
        :rtype: various
        """
        ind = logging_tools.Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))
        return self.safe_model.get(key)

    def _get_type_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: type associated with given key in type_model dict
        :rtype: various
        """
        ind = logging_tools.Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))
        return self.type_model.get(key)

    def _get_model_attr(self, model_attr_name, indent=0):
        """
        :return: model pymel attribute
        :rtype: pm.nt.Attribute
        """
        ind = logging_tools.Indent(indent)
        self._check_model_attr_name(model_attr_name)
        model_attr = getattr(self, model_attr_name)
        LOGGER.debug('{}model_attr: {}'.format(ind.nt(2), model_attr))
        return model_attr

    def _get_model_dict(self, model_attr_name, indent=0):
        """
        :param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :return: buffer_dict
        :rtype: dict
        """
        ind = logging_tools.Indent(indent)
        LOGGER.debug(BALISE)
        self._check_model_attr_name(model_attr_name)

        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}model_attr_name: {}'.format(ind.nt(), model_attr_name))

        model_attr = self._get_model_attr(model_attr_name)

        # get dict value as a single string first
        buffer_string_dict = model_attr.get()
        LOGGER.debug('{}buffer_string_dict: {} ({})'.format(
            ind.nt(3), buffer_string_dict, type(buffer_string_dict)))

        # interpret string as dict
        buffer_dict = self._string_as_dict(buffer_string_dict)
        LOGGER.debug('{}buffer_dict: {} ({})'.format(
            ind.nt(4), buffer_dict, type(buffer_dict)))

        # Check if recieved buffer_dict is an actual dict instance
        if not isinstance(buffer_dict, dict):
            raise TypeError(
                'Expected a value of type dict from attr \'self.{}\'. '
                'Got type: {}.'.format(model_attr_name, type(buffer_dict)))

        LOGGER.debug(BALISE)

        return buffer_dict

    def _set_sub_model_attr_value(self, model_attr_name, key, value, indent=0):
        """
        param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :param key: dict key to be stored in sub model dict
        :param value: value to be stored for given key in sub model dict
        """
        ind = logging_tools.Indent(indent)

        # Check given model_attr_name and raise an exception if invalid
        self._check_model_attr_name(model_attr_name)

        # find model_attr from model_attr_name and get its dict value
        buffer_dict = self._get_model_dict(model_attr_name)

        LOGGER.debug('{}self.safe_model: {}'.format(ind.nt(), self.safe_model))

        LOGGER.debug('{}buffer_dict (before): {} ({})'.format(
            ind.nt(), buffer_dict, type(buffer_dict)))

        # Update dict value
        buffer_dict[key] = value

        LOGGER.debug('{}buffer_dict (after): {} ({})'.format(
            ind.nt(), buffer_dict, type(buffer_dict)))

        LOGGER.debug('{}buffer_dict[{}]: {}'.format(
            ind.nt(), key, buffer_dict[key]))

        # Convert dict as string that can be held in a maya string attribute
        buffer_string_dict = self._dict_as_string(buffer_dict)

        LOGGER.debug('{}buffer_string_dict: {} ({})'.format(
            ind.nt(), buffer_string_dict, type(buffer_string_dict)))

        # get appropriate model_attr from model_attr_name
        model_attr = self._get_model_attr(model_attr_name)

        # set model_attr'value to buffer_string_dict value
        model_attr.set(buffer_string_dict)

        LOGGER.debug('{}model_attr.get(): {}'.format(
            ind.nt(), model_attr.get()))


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
        return self._get_model_dict('_safe_model')

    @property
    def type_model(self):
        """
        :return: dict that is contained (as a string) into self._type_model
        :rtype: dict
        """
        return self._get_model_dict('_type_model')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_value(self, attr_name, attr_value, indent=0):
        """
        convert given attr_value into a storable value, and store it as a
        string dict on model locator
        """
        ind = logging_tools.Indent(indent)
        LOGGER.info('{}{}'.format(ind.nt(), BALISE))
        # ---------------------------------------------------------------------

        LOGGER.info('Setting model attr_name {} to attr_value {}...'.format(
            attr_name, attr_value))

        attr_safe_value = self._get_value_as_safe_value(attr_value)
        LOGGER.info('{}attr_safe_value: {} ({})'.format(
            ind.nt(1), attr_safe_value, type(attr_safe_value)))

        attr_type = self._get_value_type_as_string(attr_value, indent=2)
        LOGGER.info('{}attr_type: {} ({})'.format(
            ind.nt(1), attr_type, type(attr_type)))

        settings = {
            'raw': attr_value, 'safe': attr_safe_value, 'type': attr_type}
        for key, value in settings.iteritems():
            self._set_sub_model_attr_value(
                '_{}_model'.format(key), attr_name, value)
        # ---------------------------------------------------------------------

        LOGGER.info('model is now:')
        self.print_model()
        LOGGER.info('{}{}'.format(ind.nt(), BALISE))

    def get_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: typed value, similar to the value that has been stored into
        model loc through set_value() method
        :rtype: various types depending on stored value and type
        """
        ind = logging_tools.Indent(indent)
        LOGGER.info('{}Getting value from key...'.format(ind.nt()))
        LOGGER.info('{}key: {}'.format(ind.nt(1), key))

        safe_value = self._get_safe_value(key)
        LOGGER.info('{}safe_value: {}'.format(ind.nt(2), safe_value))

        type_value = self._get_type_value(key)
        LOGGER.info('{}type_value: {}'.format(ind.nt(3), type_value))

        typed_value = self._get_typed_value(safe_value, type_value)
        LOGGER.info('{}typed_value: {}'.format(ind.nt(4), typed_value))

        return typed_value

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
        ind = logging_tools.Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Printing model...')
        safe_val_data, type_data = self.get_model()
        for key, value in safe_val_data.iteritems():
            LOGGER.info('{}\'{}\': {} ({})'.format(
                ind.nt(1), key, value, type_data.get(key)))
        LOGGER.debug(BALISE)


# -----------------------------------------------------------------------------
#  __        __          __      ___            __  ___    __        __
# |__) |  | |__) |    | /  `    |__  |  | |\ | /  `  |  | /  \ |\ | /__`
# |    \__/ |__) |___ | \__,    |    \__/ | \| \__,  |  | \__/ | \| .__/
def create_new_model_loc(model_loc_name):
    """
    Create a new ModelLoc Pymel instance using Pymel's virtualClasses
    registration methods.
    """

    try:
        LOGGER.debug("registering virtual class")
        virtualClasses.register(ModelLoc, nameRequired=False)
        # transform = mc.createNode('transform', name=model_loc_name)
        pymel_transform = ModelLoc(name=model_loc_name)
        LOGGER.debug('pymel_transform: {}'.format(pymel_transform))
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
    ind = logging_tools.Indent(0)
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
