# print 'eye_model'
import logging
import pprint
from smks_core.rigging import naming


SPACE = ' ' * 4


class EyeModel(object):
    def __init__(self):
        print 'EyeModel: {}'.format(EyeModel)
        print 'self: {}'.format(self)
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
        self.safe_val_data[name] = val
        logging.info('{}self.model.safe_val_data[name]: {}'.format(
            SPACE, self.safe_val_data.get(name)))

        logging.info(
            '{}Looking for val type and safe_val conversion...'.format(SPACE))
        logging.info('{}type(val): {}'.format(SPACE * 2, type(val)))
        types = {
            str: 'str',
            unicode: 'str',
            float: 'float',
            tuple: 'tuple',
            list: 'list',
            bool: 'bool',
            # pm.nt.Transform: 'Transform',
            # pm.Attribute: 'Attribute',
        }
        convention_types = naming.get_convention_dict()
        pprint.pprint(convention_types)
        for key, value in convention_types.iteritems():
            logging.info('{}checking if {} is of type {}'.format(
                SPACE, type(val), key))
            if isinstance(val, key):
                logging.info('{}it is!'.format(SPACE * 2))
                vtype = value
            else:
                logging.info('{}no.'.format(SPACE * 2))
        if val is None:
            logging.debug('{}val is of type: {}'.format(SPACE * 2, None))
            vtype = 'None'
        elif type(val) in types:
            logging.debug('{}val is of type: {}'.format(SPACE * 2, type(val)))
            vtype = types.get(type(val))
        elif type(val) in convention_types:
            vtype = convention_types.get(type(val))
        else:
            logging.debug('{}val is of other type: {}'.format(
                SPACE * 2, val.type()))
            vtype = val.type()

            logging.debug(
                '{}Converting and storing safe_val_data {} {}...'.format(
                    SPACE * 2, str(val), val.name()))
            self.safe_val_data[name] = str(val)

        logging.debug('{}Storing {} type ({})...'.format(SPACE, name, vtype))
        self.type_data[name] = vtype

        logging.debug('{}self.model.val_data[name]: {}'.format(
            SPACE, self.val_data.get(name)))
        logging.debug('{}self.model.safe_val_data.get({}): {}'.format(
            SPACE, name, self.safe_val_data.get(name)))
        logging.debug('{}self.model.type_data.get({}): {}'.format(
            SPACE, name, self.type_data.get(name)))

    def get(self, name):
        return self.val_data.get(name)
