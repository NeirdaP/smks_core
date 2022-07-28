from smks_core.logging import LOGGER


def ctrl_property(name, val=None):
    """
    Add a settable property on controller

    :return: class property
    :rtype: property
    """
    LOGGER.debug('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)
    LOGGER.debug('Returning pro: {}'.format(pro))
    return pro


def model_property(name, val=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        LOGGER.debug('Getting {} ({}) val...'.format(name, type(name)))
        if not self.model:
            raise RuntimeError('No self.model: {}'.format(self.model))
        # return self.model.get_value(name)
        return getattr(self.model, name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning('Setting {} ({}) to None.'.format(name, type(name)))
            if not self.model:
                raise RuntimeError('No self.model: {}'.format(self.model))
            # self.model.set_value(name, val)
            setattr(self.model, name, val)
    else:
        @pro.setter
        def pro(self, val):
            LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
                name, type(name), val, type(val)))
            LOGGER.debug('self.model: {} ({})'.format(
                self.model, type(self.model)))
            if not self.model:
                raise RuntimeError('No self.model: {}'.format(self.model))
            # self.model.set_value(name, val)
            LOGGER.info('setattr({}, {})'.format(self.model, val))
            setattr(self.model, name, val)

            LOGGER.debug('Getting output_val back...')
            # output_val = self.model.get_value(name)
            output_val = getattr(self.model, name)
            LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
    return pro


def eye_loc_property(name, val=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        LOGGER.debug('Getting {} ({}) val...'.format(name, type(name)))
        if not self.eye_loc:
            raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
        return self.eye_loc.get_value(name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning('Setting {} ({}) to None.'.format(name, type(name)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            self.eye_loc.set_value(name, val)
    else:
        @pro.setter
        def pro(self, val):
            LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
                name, type(name), val, type(val)))
            LOGGER.debug('self.eye_loc: {} ({})'.format(
                self.eye_loc, type(self.eye_loc)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            self.eye_loc.set_value(name, val)

            LOGGER.debug('Getting output_val back...')
            output_val = self.eye_loc.get_value(name)
            LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
    return pro
