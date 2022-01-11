# -*- coding: utf-8 -*-
import ast
import json
import traceback
import pymel.core as pm
from smks_core import serialization
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.naming_conventions import supamonks
from smks_core.rigging import naming

BALISE = '=' * 80


class Static(object):
    @staticmethod
    def _get_serialized_value(val, indent=0):
        """
        Convert given val into a safely storable as string value
        :param val: input value (any type)
        :parem indent: Allow the indentation of any logging message for clarity
        :return: value representation as a serialisable string
        """
        ind = Indent(indent)
        LOGGER.debug('Getting val as safe value...')
        LOGGER.debug('{}val: {}'.format(ind.nt(1), val))
        if val is None:
            return None

        if isinstance(val, basestring):
            LOGGER.debug(
                '{}val is a subtype of basestring hence already safe'
                .format(ind.nt(2)))
            return val

        safe_val = None
        while safe_val is None:
            try:
                LOGGER.debug(
                    '{}Trying serialization through json.dumps...'.format(
                        ind.nt(2)))
                safe_val = json.dumps(val)
                break
            except TypeError:
                traceback.print_exc()
                # LOGGER.debug('{}{}'.format(ind.nt(3), e))
            try:
                LOGGER.debug(
                    '{}Trying to get name() method from val...'.format(
                        ind.nt(2)))
                safe_val = val.name()
                break
            except (AttributeError, TypeError):
                traceback.print_exc()
                # LOGGER.error('{}{}'.format(ind.nt(3), e))
            try:
                LOGGER.debug(
                    '{}Trying to get name attribute from val...'.format(
                        ind.nt(2)))
                safe_val = val.name
                break
            except AttributeError:
                traceback.print_exc()
                # LOGGER.error('{}{}'.format(ind.nt(3), e))
            break
        else:
            raise ValueError('Unable to get safe_value from val: {}'.format(
                val, type(val)))

        if safe_val is None:
            raise RuntimeError(
                'Unable to determine a safe_val from val {} (type: {})'.format(
                    val, type(val)))

        LOGGER.debug('Returning safe_val: {} ({})'.format(
            safe_val, type(safe_val)))
        return safe_val

    @classmethod
    def _get_serialized_value_type(cls, input_value, indent=0):
        """
        Get type from value
        :return: string type from given value
        :rtype: str
        """
        ind = Indent(indent)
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
        cls._print_dict(entry_types)
        for key, value in entry_types.iteritems():
            LOGGER.debug('{}- {}: {}'.format(ind.nt(2), key, value))

        # Catch naming convention instance
        convention_name_dict = naming.get_convention_name_dict()
        LOGGER.debug('{}convention_name_dict:'.format(ind.nt(1)))
        for key, value in convention_name_dict.iteritems():
            LOGGER.debug('{}{}: {}'.format(ind.nt(2), key, value))

        if input_value in convention_name_dict.keys():
            LOGGER.info(
                'Identified naming_convention from input_value: {}'.format(
                    ind.nt(1), input_value))
            output_value = convention_name_dict.get(input_value)
            LOGGER.info('{}output_value: {}'.format(ind.nt(2), output_value))
            raise RuntimeError('TMP')
            return output_value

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
    def _get_serialized_key(input_string):
        if not isinstance(input_string, basestring):
            raise TypeError(
                'input_string {} is of type {} and is not serialized.'.format(
                    input_string, type(input_string)))
        return input_string

    @staticmethod
    def _get_pymel_instance(input_value, real_type, ns='', indent=0):
        ind = Indent(indent)
        LOGGER.debug('{}returning Pymel Instance from {}...'.format(
            ind.nt(2), real_type))
        valid_pymel_instance = None
        existing_nodes = pm.ls('::{}'.format(input_value))
        LOGGER.debug('{}existing_nodes: {}'.format(ind.nt(3), existing_nodes))
        if len(existing_nodes) > 1:
            raise IndexError(
                'More than one existing node has been found for \'{}\' with '
                'namespace \'{}\''.format(input_value, ns))

        for val in existing_nodes:
            LOGGER.debug('val: {} ({})'.format(val, type(val)))
            try:
                valid_pymel_instance = pm.PyNode(val)
                LOGGER.debug('valid_pymel_instance: {}'.format(
                    valid_pymel_instance))
            except (pm.MayaNodeError, pm.MayaAttributeError) as e:
                LOGGER.error(
                    'Failed to cast a Pymel Instance from {}'.format(val))
                LOGGER.warning(e)

        if valid_pymel_instance is None:
            LOGGER.info('namespace: {}'.format(ns))
            LOGGER.error(
                'Unable to return a valid pymel instance from: {} (ns: {})'
                .format(input_value, ns))
        return valid_pymel_instance

    @classmethod
    def _get_unserialized_value(cls, serialized_packed_value, ns='', indent=0):
        """
        :param serialized_value: safe value representation (string, unicode)
        :param serialized_type_value: safe type representation (str, unicode)
        :return: typed value according to both serialized_value and
        serialized_type_value args
        :rtype: various types depending on type name
        """
        ind = Indent(indent)

        LOGGER.debug(BALISE)
        serialized_value, serialized_type_value = serialized_packed_value
        LOGGER.debug('{}Getting unserialized_value...'.format(ind.nt()))
        LOGGER.debug('{}serialized_value: {} ({})'.format(
            ind.nt(1), serialized_value, type(serialized_value)))
        LOGGER.debug('{}serialized_type_value: {} ({})'.format(
            ind.nt(1), serialized_type_value, type(serialized_type_value)))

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
            'joint': pm.nt.Joint,
            'ffd': pm.nt.Ffd,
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

        LOGGER.debug(
            '{}Getting real_type from serialized_type_value \'{}\'...'.format(
                ind.nt(1), serialized_type_value))
        real_type = all_types.get(serialized_type_value)
        LOGGER.debug('{}real_type: {}'.format(ind.nt(2), real_type))

        LOGGER.debug('{}Returning typed_value from real_type...'.format(
            ind.nt(3)))

        if real_type is None:
            if serialized_type_value != 'None':
                LOGGER.warning(
                    'Got real_type {} from serialized_type_value: {} ({})'
                    .format(
                        real_type, serialized_type_value,
                        type(serialized_type_value)))
            LOGGER.debug('{}Returning None.'.format(ind.nt(4)))
            return None
        elif real_type in iterable_types.values():
            evaluated_value = ast.literal_eval(serialized_value)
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
        elif real_type in pymel_types.values():
            LOGGER.debug(
                '{}real_type is in pymel_instances.values()!'.format(
                    ind.nt(4), real_type))
            LOGGER.debug('{}-> Returning pymel_instance...'.format(
                ind.nt(5)))
            return cls._get_pymel_instance(
                serialized_value, real_type, ns=ns, indent=3)
        elif real_type:
            LOGGER.debug('{}Returning Standard Instance of {} ({})'.format(
                ind.nt(4), real_type, type(real_type)))
            # return_value = json.loads(value)
            return real_type(serialized_value)

        raise RuntimeError(
            'Unable to determine any correct output from '
            'serialized_packed_value: {}'.format(
                serialized_packed_value))

    @staticmethod
    def _get_value_from_dict(attr_name, buffer_dict, indent=0):
        """
        Return queried value from buffer dict if key exists or raise an error.
        :return: value associated with given key 'attr_name' from buffer_dict
        :rtype: Various
        """
        ind = Indent(indent)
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
    def _serialize_dict(input_dict):
        """
        :param input_dict: python dict to convert into a string (unicode)
        :return: unicode representation of given input_dict
        :rtype: unicode
        """
        return serialization.serialize_dict(input_dict)

    @staticmethod
    def _unserialize_dict(input_string):
        """
        :param input_string: python string to convert into a dict
        :return: dict interpretation of given input_string
        :rtype: dict
        """
        if not isinstance(input_string, basestring):
            raise TypeError(
                'Expected an input_string of type {}, got {}'.format(
                    basestring, type(input_string)))
        return serialization.unserialize_dict(input_string)

    @staticmethod
    def _print_dict(input_dict, indent=0):
        ind = Indent(indent)
        for key, value in input_dict.iteritems():
            LOGGER.debug('{}{}: {}'.format(ind.nt(1), key, value))
