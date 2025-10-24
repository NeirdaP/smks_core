from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent

BALISE = '=' * 80


class Private(object):
    """
    Private methods holder class
    """
    #      ___ ___  __     __       ___  ___
    #  /\   |   |  |__) | |__) |  |  |  |__
    # /~~\  |   |  |  \ | |__) \__/  |  |___
    @classmethod
    def _check_model_attr_name(cls, model_attr_name):
        """
        Raise an error if given models attribute name is not part of the
        registered models names
        """
        if model_attr_name not in cls._registered_models:
            raise NameError(
                'Given model_attr_name \'{}\' is not a valid sub models name '
                '({})'.format(model_attr_name, cls._registered_models))

    def _get_model_attr(self, model_attr_name, indent=0):
        """
        :return: models pymel attribute
        :rtype: pm.nt.Attribute
        """
        ind = Indent(indent)
        self._check_model_attr_name(model_attr_name)
        model_attr = getattr(self, model_attr_name)
        LOGGER.debug('{}model_attr: {}'.format(ind.nt(2), model_attr))
        return model_attr

    def _get_safe_serialized_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: value associated with given key in safe_model dict
        :rtype: various
        """
        ind = Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting models attr dict...')
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))
        if key not in list(self.safe_model.keys()):
            LOGGER.debug('self.safe_model:')
            self._print_dict(self.safe_model)
            message = 'key {} does not exist in self.safe_model.'.format(
                key)
            LOGGER.debug(message)
        return self.safe_model.get(key)

    def _get_type_serialized_value(self, key, indent=0):
        """
        :param key: dict key that will allo to get corresponding type and value
        :return: type associated with given key in type_model dict
        :rtype: various
        """
        ind = Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting models attr dict...')
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))
        return self.type_model.get(key)

    #  __     __  ___
    # |  \ | /  `  |
    # |__/ | \__,  |
    def _get_serialized_dict(self, model_attr_name, indent=0):
        """
        :param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :return: buffer_dict
        :rtype: dict
        """
        ind = Indent(indent)
        self._check_model_attr_name(model_attr_name)

        LOGGER.debug('Getting models attr dict...')
        LOGGER.debug('{}model_attr_name: {}'.format(ind.nt(), model_attr_name))

        model_attr = self._get_model_attr(model_attr_name)

        # get dict value as a single string first
        serialized_dict = model_attr.get()
        LOGGER.debug('{}serialized_dict: {} ({})'.format(
            ind.nt(3), serialized_dict, type(serialized_dict)))
        return serialized_dict

    def _get_unserialized_dict(self, model_attr_name, indent=0):
        """
        :param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :return: buffer_dict
        :rtype: dict
        """
        ind = Indent(indent)
        LOGGER.debug(BALISE)

        # get dict value as a single string first
        serialized_dict = self._get_serialized_dict(model_attr_name)

        # interpret string as dict
        unserialized_dict = self._unserialize_dict(serialized_dict)
        LOGGER.debug('{}unserialized_dict: {} ({})'.format(
            ind.nt(4), unserialized_dict, type(unserialized_dict)))

        # Check if recieved unserialized_dict is an actual dict instance
        if not isinstance(unserialized_dict, dict):
            raise TypeError(
                'Expected a value of type dict from attr \'self.{}\'. '
                'Got type: {}.'.format(
                    model_attr_name, type(unserialized_dict)))

        LOGGER.debug(BALISE)

        return unserialized_dict

    def _set_unserialized_dict(
            self, model_attr_name, unserialized_dict, indent=0):
        """
        Serialize given unserialized dict and store in into string attribute
        :param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :param unserialized_dict: (dict)
        :return: buffer_dict
        :rtype: dict
        """
        ind = Indent(indent)
        self._check_model_attr_name(model_attr_name)

        LOGGER.debug('{}Setting Unserialized dict to model_attr {}...'.format(
            ind.nt(), model_attr_name))
        LOGGER.debug('{}model_attr_name: {}'.format(
            ind.nt(1), model_attr_name))

        model_attr = self._get_model_attr(model_attr_name)
        serialized_dict = self._serialize_dict(unserialized_dict)
        model_attr.set(serialized_dict)

    def _get_dict_from_attribute(self, model_attr_name, indent=0):
        """
        :return: dict from serialized dict value, stored as a string in
        model_attr-name
        :rtype: dict
        """
        ind = Indent(indent)

        # Check given model_attr_name and raise an exception if invalid
        self._check_model_attr_name(model_attr_name)

        # find model_attr from model_attr_name and get its dict value
        buffer_dict = self._get_unserialized_dict(model_attr_name)

        # Print dict (in debug mode)
        LOGGER.debug('{}buffer_dict ({}):'.format(ind.nt(), type(buffer_dict)))
        self._print_dict(buffer_dict)
        return buffer_dict

    def _set_sub_model_attr_value(self, model_attr_name, key, value, indent=0):
        """
        param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :param key: dict key to be stored in sub models dict
        :param value: value to be stored for given key in sub models dict
        """
        ind = Indent(indent)

        LOGGER.debug('{}self.safe_model: {}'.format(ind.nt(), self.safe_model))

        sub_model_dict = self._get_dict_from_attribute(
            model_attr_name, indent=indent + 1)

        # Update dict value
        sub_model_dict[key] = value

        LOGGER.debug('{}sub_model_dict (after): {} ({})'.format(
            ind.nt(), sub_model_dict, type(sub_model_dict)))

        LOGGER.debug('{}sub_model_dict[{}]: {}'.format(
            ind.nt(), key, sub_model_dict[key]))

        # Convert dict as string that can be held in a maya string attribute
        serialized_sub_model_dict = self._serialize_dict(sub_model_dict)

        LOGGER.debug('{}serialized_sub_model_dict: {} ({})'.format(
            ind.nt(), serialized_sub_model_dict,
            type(serialized_sub_model_dict)))

        # get appropriate model_attr from model_attr_name
        model_attr = self._get_model_attr(model_attr_name)

        # set model_attr'value to serialized_sub_model_dict value
        model_attr.set(serialized_sub_model_dict)

        LOGGER.debug('{}model_attr.get(): {}'.format(
            ind.nt(), model_attr.get()))
