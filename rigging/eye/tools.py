import logging


def cdistant_property(name):
    logging.debug('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)
    logging.debug('Returning pro: {}'.format(pro))
    return pro


def clocal_property(name, val):
    logging.debug('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)
    logging.debug('Returning pro: {}'.format(pro))
    return pro


def mdistant_property(name):
    @property
    def pro(self):
        return getattr(self.model, name)
    return pro


def mlocal_property(name, val):
    @property
    def pro(self):
        return getattr(self.model, name)

    @pro.setter
    def pro(self, val):
        setattr(self.model, name, val)
    return pro
