import logging


def local_property(name, val):
    # Properties Factory
    # name = '_' + name
    logging.info('adding local property {}...'.format(name))

    @property
    def pro(self):
        # return getattr(self, name)
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)

    # if not hasattr(instance, name):
    #     logging.info('Instance {} has no {} property'.format(instance, name))
    logging.info('returning property {}...'.format(name))
    return pro
