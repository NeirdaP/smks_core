# print 'eye_model'
import logging
# import pprint

SPACE = ' ' * 4


class EyeModel(object):
    def __init__(self):
        logging.debug('EyeModel: {}'.format(EyeModel))
        logging.debug('self: {}'.format(self))
        super(EyeModel, self).__init__()

        # Default Settings
        self.val_data = {}
        self.safe_val_data = {}
        self.type_data = {}
