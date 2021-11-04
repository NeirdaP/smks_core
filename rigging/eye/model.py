# print 'eye_model'
from smks_core.utils.python import logging_tools
# import pprint

SPACE = ' ' * 4


class EyeModel(object):
    def __init__(self):
        LOGGER.debug('EyeModel: {}'.format(EyeModel))
        LOGGER.debug('self: {}'.format(self))
        super(EyeModel, self).__init__()

        # Default Settings
        self.val_data = {}
        self.safe_val_data = {}
        self.type_data = {}
