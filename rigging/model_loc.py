# -*- coding: utf-8 -*-
from smks_core.utils.python import logging_tools
import pymel.core as pm
import traceback
# import pprint
from smks_core.utils.python import dict_tools
from pymel.internal.factories import virtualClasses
from smks_core.rigging import naming
# from maya import cmds as mc

LOGGER = logging_tools.get_smks_core_logger()
SPACE = ' ' * 4
BALISE = '=' * 80


class CustomTransform(pm.nt.Transform):
    """
    this is an example of how to create your own subdivisions of existing
    nodes.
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


class ModelLoc(CustomTransform):
    """
    Create a python object that can be fully stored into a Maya locator and
    extracted back as a model dict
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

    @classmethod
    def _check_model_attr_name(cls, model_attr_name):
        if model_attr_name not in cls._registered_models:
            raise NameError(
                'Given model_attr_name \'{}\' is not a valid sub model name '
                '({})'.format(model_attr_name, cls._registered_models))

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _get_type_from_value(value, indent=0):
        """
        Get type from value
        :return: string type from given value
        :rtype: str
        """
        LOGGER.debug('{}Getting value type...'.format(SPACE * indent, value))
        LOGGER.debug('{}value: {}'.format(SPACE * (indent + 1), value))
        entry_types = {
            str: 'str',
            unicode: 'str',
            float: 'float',
            tuple: 'tuple',
            list: 'list',
            bool: 'bool',
            # pm.nt.Transform: 'Transform',
            # pm.Attribute: 'Attribute',
        }

        # Catch naming convention instance
        convention_name_dict = naming.get_convention_name_dict()
        LOGGER.debug('{}convention_name_dict:'.format(SPACE * (indent + 1)))
        for key, value in convention_name_dict.iteritems():
            LOGGER.debug('{}{}: {}'.format(SPACE * (indent + 2), key, value))

        if value in convention_name_dict.keys():
            return convention_name_dict.get(value)

        # entry_types.update(convention_name_dict)

        LOGGER.debug('{}entry_types:'.format(SPACE * (indent + 1)))
        for key, value in entry_types.iteritems():
            LOGGER.debug('{}- {}: {}'.format(SPACE * (indent + 2), key, value))

        vtype = type(value)
        LOGGER.debug('{}vtype: {}'.format(SPACE * (indent + 1), vtype))
        if value is None:
            LOGGER.debug('{}value is {}'.format(SPACE * (indent + 2), value))
            vtype = 'None'

        if vtype in entry_types.keys():
            LOGGER.debug('{}vtype is in {}'.format(
                SPACE * (indent + 2), entry_types))
            vtype = entry_types.get(vtype)
        else:
            LOGGER.debug('{}vtype is not in {}'.format(
                SPACE * (indent + 2), entry_types))
            vtype = value.type()

        LOGGER.debug('{}Returning vtype: {}'.format(
            SPACE * (indent + 1), vtype))
        return vtype
        raise RuntimeError('Not implemented yet.')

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

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_model_attr(self, model_attr_name):
        """
        :return: model pymel attribute
        :rtype: pm.nt.Attribute
        """
        self._check_model_attr_name(model_attr_name)
        model_attr = getattr(self, model_attr_name)
        LOGGER.debug('{}model_attr: {}'.format(SPACE * 2, model_attr))
        return model_attr

    def _get_model_dict(self, model_attr_name):
        """
        :param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :return: buffer_dict
        :rtype: dict
        """
        LOGGER.debug(BALISE)
        self._check_model_attr_name(model_attr_name)

        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}model_attr_name: {}'.format(SPACE, model_attr_name))

        model_attr = self._get_model_attr(model_attr_name)

        # get dict value as a single string first
        buffer_string_dict = model_attr.get()
        LOGGER.debug('{}buffer_string_dict: {} ({})'.format(
            SPACE * 3, buffer_string_dict, type(buffer_string_dict)))

        # interpret string as dict
        buffer_dict = self._string_as_dict(buffer_string_dict)
        LOGGER.debug('{}buffer_dict: {} ({})'.format(
            SPACE * 4, buffer_dict, type(buffer_dict)))

        if not isinstance(buffer_dict, dict):
            raise TypeError(
                'Expected a value of type dict from attr \'self.{}\'. '
                'Got type: {}.'.format(model_attr_name, type(buffer_dict)))

        LOGGER.debug(BALISE)

        return buffer_dict

    def _set_sub_model_attr_value(self, model_attr_name, key, value):
        """
        param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :param key: dict key to be stored in sub model dict
        :param value: value to be stored for given key in sub model dict
        """
        self._check_model_attr_name(model_attr_name)
        model_attr = self._get_model_attr(model_attr_name)
        buffer_dict = self._get_model_dict(model_attr_name)
        LOGGER.debug('{}self.safe_model: {}'.format(SPACE, self.safe_model))

        LOGGER.debug('{}buffer_dict (before): {} ({})'.format(
            SPACE, buffer_dict, type(buffer_dict)))
        buffer_dict[key] = value
        LOGGER.debug('{}buffer_dict (after): {} ({})'.format(
            SPACE, buffer_dict, type(buffer_dict)))
        LOGGER.debug('{}buffer_dict[{}]: {}'.format(
            SPACE, key, buffer_dict[key]))
        buffer_string_dict = self._dict_as_string(buffer_dict)
        LOGGER.debug('{}buffer_string_dict: {} ({})'.format(
            SPACE, buffer_string_dict, type(buffer_string_dict)))

        model_attr.set(buffer_string_dict)

        LOGGER.debug('{}model_attr.get(): {}'.format(SPACE, model_attr.get()))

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

    #  __   ___ ___           ___ ___       __   __   __
    # /__` |__   |      |\/| |__   |  |__| /  \ |  \ /__`
    # .__/ |___  |      |  | |___  |  |  | \__/ |__/ .__/
    def set_model_attr_value(self, attr_name, attr_value):
        """
        convert given attr_value into a storable value, and store it as a
        string dict on model locator
        """
        LOGGER.debug(BALISE)
        # ---------------------------------------------------------------------

        LOGGER.debug('Setting model attr_name {} to attr_value {}...'.format(
            attr_name, attr_value))

        attr_safe_value = attr_value

        attr_type = self._get_type_from_value(attr_value, indent=2)
        LOGGER.debug('{}attr_type: {} ({})'.format(
            SPACE, attr_type, type(attr_type)))

        self._set_sub_model_attr_value('_raw_model', attr_name, attr_value)
        self._set_sub_model_attr_value(
            '_safe_model', attr_name, attr_safe_value)
        self._set_sub_model_attr_value('_type_model', attr_name, attr_type)

        # ---------------------------------------------------------------------
        LOGGER.debug(BALISE)

    #  __   ___ ___           ___ ___       __   __   __
    # / _` |__   |      |\/| |__   |  |__| /  \ |  \ /__`
    # \__> |___  |      |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def get_value_from_dict(attr_name, buffer_dict):
        """
        Return queried value from buffer dict is key exists or raise an error.
        :return: value associated with given key 'attr_name' from buffer_dict
        :rtype: Various
        """
        if not isinstance(buffer_dict, dict):
            raise TypeError(
                'Expected a buffer_dict of type dict, got {}'.format(
                    type(buffer_dict)))
        if attr_name not in buffer_dict.keys():
            raise KeyError('attr_name {} is not in buffer_dict.keys().'.format(
                attr_name))
        model_attr_value = buffer_dict.get(attr_name)
        LOGGER.debug('{}model_attr_value: {}'.format(
            SPACE * 3, model_attr_value))
        LOGGER.debug(BALISE)
        return model_attr_value

    def get_model_attr_value(self, key):
        """
        :return: value associated with given key in safe_model dict
        :rtype: various
        """
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}key: {}'.format(SPACE, key))
        buffer_dict = self.safe_model
        LOGGER.debug('{}buffer_dict: {}'.format(SPACE * 2, buffer_dict))
        return self.get_value_from_dict(key, buffer_dict)

    def get_model_attr_type(self, key):
        """
        :return: type associated with given key in type_model dict
        :rtype: various
        """
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}key: {}'.format(SPACE, key))
        buffer_dict = self.type_model
        LOGGER.debug('{}buffer_dict: {}'.format(SPACE * 2, buffer_dict))
        return buffer_dict.get(key)

    def get_model(self):
        """
        :return: a tuple containing safe_model and type_model
        :rtype: tuple
        """
        return self.safe_model, self.type_model


def create_new_model_loc(model_loc_name):
    """
    Create a new ModelLoc Pymel instance
    """
    import traceback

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
    LOGGER.info(BALISE)
    errors = []
    try:
        LOGGER.info('Creating model_loc...')
        model_loc = create_new_model_loc('test_loc')
        LOGGER.info('{}model_loc: {}'.format(SPACE, model_loc))
        test_values = {
            'int_tuple': (1, 0, 1),
            'int_list': [1, 1, 1],
            'name_str': 'my_node_name',
            'naming_convention': naming.DEFAULT_NAMING_CONVENTION,
        }

        LOGGER.info('{}Starting test values...'.format(SPACE * 2))
        for key, value in test_values.iteritems():

            LOGGER.info('{}Setting test value: {}: {})'.format(
                SPACE * 3, key, value))
            LOGGER.info('{}key: {} ({})'.format(SPACE * 4, key, type(key)))
            LOGGER.info('{}value: {} ({})'.format(
                SPACE * 4, value, type(value)))

            model_loc.set_model_attr_value(key, value)

            LOGGER.debug('{}model_loc.safe_model: {}'.format(
                SPACE * 4, model_loc.safe_model))
            LOGGER.info('{}Getting test value back...'.format(SPACE * 3))
            output_value = model_loc.get_model_attr_value(key)
            LOGGER.info('{}Comparing value with output_value...'.format(
                SPACE * 4))
            LOGGER.info('{}value: {} ({})'.format(
                SPACE * 5, value, type(value)))
            LOGGER.info('{}output_value: {} ({})'.format(
                SPACE * 5, output_value, type(output_value)))
            if output_value != value:
                raise ValueError('output_value does not match input value.')
            if type(output_value) != type(value):
                raise TypeError('output type does not match input type')
            LOGGER.info('{}Success!'.format(SPACE * 6))
    except Exception as e:
        LOGGER.error(e.message)
        errors.append(e.message)
        traceback.print_exc()
    finally:
        LOGGER.info('Deleting model_loc: {}...'.format(model_loc))
        LOGGER.info(BALISE)
        if not errors:
            LOGGER.info('Test Ended without any error! :)')
        else:
            LOGGER.error('Test Ended with {} errors'.format(len(errors)))
        pm.delete(model_loc)
        LOGGER.info(BALISE)
