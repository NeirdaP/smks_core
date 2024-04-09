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
        if not self.model:
            raise RuntimeError('No self.model: {}'.format(self.model))
        if not hasattr(self.model, name):
            self.model.__dict__[name] = val
        return getattr(self.model, name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning('Setting {} ({}) to None.'.format(name, type(name)))
            if not self.model:
                raise RuntimeError('No self.model: {}'.format(self.model))
            setattr(self.model, name, val)
    else:
        @pro.setter
        def pro(self, val):
            if not self.model:
                raise RuntimeError('No self.model: {}'.format(self.model))
            setattr(self.model, name, val)
    return pro


def view_property(name):
    """
    Add a read-only property on view

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        if not self.view:
            raise RuntimeError('No self.view: {}'.format(self.view))
        return getattr(self.view, name)
    return pro


def limb_loc_property(name, val=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        LOGGER.debug('Getting {} ({}) val...'.format(name, type(name)))
        if not self.pymel_limb:
            raise RuntimeError('No self.eye_loc: {}'.format(self.pymel_limb))
        return self.pymel_limb.get_value(name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning('Setting {} ({}) to None.'.format(name, type(name)))
            if not self.pymel_limb:
                raise RuntimeError('No self.eye_loc: {}'.format(self.pymel_limb))
            self.pymel_limb.set_value(name, val)
    else:
        @pro.setter
        def pro(self, val):
            LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
                name, type(name), val, type(val)))
            LOGGER.debug('self.eye_loc: {} ({})'.format(
                self.pymel_limb, type(self.pymel_limb)))
            if not self.pymel_limb:
                raise RuntimeError('No self.eye_loc: {}'.format(self.pymel_limb))
            self.pymel_limb.set_value(name, val)

            LOGGER.debug('Getting output_val back...')
            output_val = self.pymel_limb.get_value(name)
            LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
    return pro
