# print 'eye_model'
import logging
# import pprint
from smks_core.rigging.eye import tools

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

    def set(self, name, val):
        """
        Sets an attribute type and value representation into:
        - val_data
        - safe_val_data
        - type_data
        """
        logging.info("Setting property '{}' to val: {}...".format(name, val))

        self.val_data[name] = val
        self.type_data[name] = tools._get_value_type(val)
        self.safe_val_data[name] = tools._get_safe_value(val)

        logging.info('{}self.model.val_data[name]: {}'.format(
            SPACE, self.val_data.get(name)))
        logging.info('{}self.model.safe_val_data.get({}): {} ({})'.format(
            SPACE, name, self.safe_val_data.get(name),
            type(self.safe_val_data.get(name))))
        logging.info('{}self.model.type_data.get({}): {}'.format(
            SPACE, name, self.type_data.get(name)))

    def get(self, name):
        return self.val_data.get(name)
