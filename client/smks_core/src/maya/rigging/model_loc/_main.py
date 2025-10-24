# -*- coding: utf-8 -*-
from ._abstract_model_loc import AbstractModelLoc
from ._static import Static
from ._private import Private
from smks_core.src.smks_utils.logging.constants import BALISE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent


# -----------------------------------------------------------------------------
class ModelLoc(AbstractModelLoc, Static, Private):
    """
    Create a python object that can be fully stored into a Maya locator and
    extracted back as a models dict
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
        string dict on models locator
        """
        ind = Indent(indent)
        LOGGER.debug('{}{}'.format(ind.nt(), BALISE))
        LOGGER.debug('{}Setting value...'.format(ind.nt()))
        LOGGER.debug('{}attr_name: {}'.format(ind.nt(1), attr_name))
        LOGGER.debug('{}attr_value: {}'.format(ind.nt(1), attr_value))

        # Get serialized dict
        serialized_key = self._get_serialized_key(attr_name)
        serialized_value = self._get_serialized_value(attr_value)
        serialized_value_type = self._get_serialized_value_type(attr_value)
        LOGGER.debug('{}serialized_key: {}'.format(
            ind.nt(1), serialized_key))
        LOGGER.debug('{}serialized_value: {}'.format(
            ind.nt(1), serialized_value))
        LOGGER.debug('{}serialized_value_type: {}'.format(
            ind.nt(1), serialized_value_type))

        settings = {
            # 'raw': attr_value,
            'safe': serialized_value,
            'type': serialized_value_type
        }
        for key, value in settings.items():
            model_name = '_{}_model'.format(key)
            unserialized_dict = self._get_unserialized_dict(model_name)

            # Check serialized key
            if not isinstance(serialized_key, str):
                raise TypeError(
                    'Expected a serialized_key of type {}, got {}'.format(
                        str, type(serialized_key)))

            if key == 'safe':
                # check serialized value
                if not isinstance(value, str):
                    if value is None:
                        value = 'None'
                    else:
                        raise TypeError(
                            'Expected a serialized_value of type {}, got {}'
                            .format(str, type(value)))

            unserialized_dict[serialized_key] = value
            self._set_unserialized_dict(
                model_name, unserialized_dict, indent=indent + 1)

        LOGGER.debug('models is now:')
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
        :param key: dict key that will allow to get corresponding type and
        value
        :type key: str
        :return: typed value, similar to the value that has been stored into
        models loc through set_value() method
        :rtype: various rigging depending on stored value and type
        """
        ind = Indent(indent)
        LOGGER.debug('{}Getting unserialized value from key...'.format(
            ind.nt()))
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))

        try:
            LOGGER.debug('{}self.namespace(): {}'.format(
                ind.nt(1), self.namespace()))

            serialized_value = self.get_serialized_value(key)
            LOGGER.debug('{}serialized_value: {}'.format(
                ind.nt(1), serialized_value))

            unserialized_value = self._get_unserialized_value(
                serialized_value, ns=self.namespace, indent=indent + 2)
            LOGGER.debug(
                '{}unserialized_value: {}'.format(
                    ind.nt(4), unserialized_value))

            return unserialized_value
        except RuntimeError as e:
            raise RuntimeError(
                'Unable to get value from key: "{}" ({})'.format(
                    key, str(e)))

    def get_model(self):
        """
        :return: a tuple containing safe_model and type_model
        :rtype: tuple
        """
        return self.safe_model, self.type_model

    def print_model(self, indent=0):
        """
        Print models returned by self.get_model() method
        """
        ind = Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Printing models...')
        safe_val_data, type_data = self.get_model()
        for key, value in safe_val_data.items():
            LOGGER.debug('{}\'{}\': {} ({})'.format(
                ind.nt(1), key, value, type_data.get(key)))
        LOGGER.debug(BALISE)
