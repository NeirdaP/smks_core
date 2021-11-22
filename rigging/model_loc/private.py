from smks_core.logging import LOGGER, Indent

BALISE = '=' * 80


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
        ind = Indent(indent)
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
        ind = Indent(indent)
        LOGGER.debug(BALISE)
        LOGGER.debug('Getting model attr dict...')
        LOGGER.debug('{}key: {}'.format(ind.nt(), key))
        return self.type_model.get(key)

    def _get_model_attr(self, model_attr_name, indent=0):
        """
        :return: model pymel attribute
        :rtype: pm.nt.Attribute
        """
        ind = Indent(indent)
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
        ind = Indent(indent)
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
        buffer_dict = self._get_model_dict(model_attr_name)

        # Print dict (in debug mode)
        LOGGER.debug('{}buffer_dict ({}):'.format(ind.nt(), type(buffer_dict)))
        self._print_dict(buffer_dict)
        return buffer_dict

    def _set_sub_model_attr_value(self, model_attr_name, key, value, indent=0):
        """
        param model_attr_name: One of this three string values:
        _raw_model, _safe_model, _type_model
        :param key: dict key to be stored in sub model dict
        :param value: value to be stored for given key in sub model dict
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
        sub_model_string_dict = self._dict_as_string(sub_model_dict)

        LOGGER.debug('{}sub_model_string_dict: {} ({})'.format(
            ind.nt(), sub_model_string_dict, type(sub_model_string_dict)))

        # get appropriate model_attr from model_attr_name
        model_attr = self._get_model_attr(model_attr_name)

        # set model_attr'value to sub_model_string_dict value
        model_attr.set(sub_model_string_dict)

        LOGGER.debug('{}model_attr.get(): {}'.format(
            ind.nt(), model_attr.get()))
