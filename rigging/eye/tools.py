import logging
import pprint
import ast
import pymel.core as pm
from smks_core.utils.maya import selection
from . import exceptions, lib


SPACE = ' ' * 4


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
        logging.info('Getting {} val...'.format(name))
        return self.model.val_data.get(name)
    return pro


def mlocal_property(name, val):
    @property
    def pro(self):
        logging.debug('Getting {} val...'.format(name))
        return self.model.val_data.get(name)

    @pro.setter
    def pro(self, val):
        logging.debug('Storing {} val ({})...'.format(name, val))
        self.model.val_data[name] = val
        self.model.safe_val_data[name] = val
        logging.debug('{}self.model.val_data[name]: {}'.format(
            SPACE, self.model.val_data.get(name)))
        logging.debug('{}self.model.safe_val_data[name]: {}'.format(
            SPACE, self.model.safe_val_data.get(name)))

        # self.model.type_data = {}
        logging.debug('{}type(val): {}'.format(SPACE, type(val)))
        types = {
            str: 'str',
            float: 'float',
            tuple: 'tuple',
            # pm.nt.Transform: 'Transform',
            # pm.Attribute: 'Attribute',
        }
        if val is None:
            logging.debug('{}val is of type: {}'.format(SPACE * 2, None))
            vtype = 'None'
        elif type(val) in types:
            logging.debug('{}val is of type: {}'.format(SPACE * 2, type(val)))
            vtype = types.get(type(val))
        else:
            logging.debug('{}val is of other type: {}'.format(
                SPACE * 2, val.type()))
            vtype = val.type()
            logging.debug('{}Storing safe_val_data {} {}...'.format(
                SPACE * 2, str(val), val.name()))
            self.model.safe_val_data[name] = str(val)

        logging.debug('{}self.model.safe_val_data.get({}): {}'.format(
            SPACE, name, self.model.safe_val_data.get(name)))
        logging.debug('{}Storing {} type ({})...'.format(SPACE, name, vtype))
        self.model.type_data[name] = vtype
        # pprint.pprint(self.model.type_data)
    return pro


def mtype_property(name):
    @property
    def pro(self):
        logging.debug('Getting {} type...'.format(name))
        return self.model.type_data.get(name)


def get_selected_eye_locs():
    eye_locs = []
    selected_items = selection.get_selected_transforms()
    logging.debug('selected_items: {}'.format(selected_items))
    for item in selected_items:
        logging.debug('{}- {}'.format(SPACE, item.name()))
        logging.debug('{}attr:'.format(SPACE * 2))
        for attr in item.listAttr():
            logging.debug('{}- {}'.format(SPACE * 3, attr.attrName()))
            if lib.EYE_LOC_ATTR in attr.attrName():
                eye_locs.append(item)
    return eye_locs


def get_stored_model(eye_loc):
    """exctract model representation from eye_loc_attr."""
    eye_loc_attr = pm.Attribute('.'.join([eye_loc.name(), lib.EYE_LOC_ATTR]))
    string_value = eye_loc_attr.get()
    logging.info('string_value: {}'.format(string_value))
    if string_value == '':
        raise exceptions.StoredModelError(
            'Attribute "{}" has an empty value'.format(eye_loc_attr.name()))
    stored_dict = ast.literal_eval(string_value)
    logging.info('stored_dict: {}'.format(stored_dict))
    return stored_dict
