import logging


def ctrl_property(name, val):
    logging.info('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)
    logging.info('Returning pro: {}'.format(pro))
    return pro


def model_property(name, val):
    @property
    def pro(self):
        return getattr(self.model, name)

    @pro.setter
    def pro(self, val):
        setattr(self.model, name, val)
    return pro
