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


def format_value(value, type_name):
    types = {
        'str': str,
        'float': float,
        'tuple': tuple,
        'list': list,
        'transform': pm.PyNode,
        'attribute': pm.Attribute
    }
    correct_type = types.get(type_name)
    logging.info('correct_type: {}'.format(correct_type))
    if correct_type is None:
        return None
    return correct_type(value)


def mdistant_property(name):
    @property
    def pro(self):
        logging.info('Getting {} val...'.format(name))
        return self.model.val_data.get(name)
    return pro


def set_property(model, name, val):
    logging.debug('Storing {} val ({})...'.format(name, val))
    model.val_data[name] = val
    model.safe_val_data[name] = val
    logging.debug('{}self.model.val_data[name]: {}'.format(
        SPACE, model.val_data.get(name)))
    logging.debug('{}self.model.safe_val_data[name]: {}'.format(
        SPACE, model.safe_val_data.get(name)))

    # self.model.type_data = {}
    logging.debug('{}type(val): {}'.format(SPACE, type(val)))
    types = {
        str: 'str',
        float: 'float',
        tuple: 'tuple',
        list: 'list',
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
        model.safe_val_data[name] = str(val)

    logging.debug('{}self.model.safe_val_data.get({}): {}'.format(
        SPACE, name, model.safe_val_data.get(name)))
    logging.debug('{}Storing {} type ({})...'.format(SPACE, name, vtype))
    model.type_data[name] = vtype


def mlocal_property(name, val):
    @property
    def pro(self):
        logging.debug('Getting {} val...'.format(name))
        return self.model.val_data.get(name)

    @pro.setter
    def pro(self, val):
        set_property(self.model, name, val)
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


def string_as_dict(string_input):
    logging.info('string_input: {}'.format(string_input))
    if string_input == '':
        raise exceptions.StoredModelError('String input should not be empty')
    clean_string = string_input.replace('null', 'None')
    logging.info('clean_string: {}'.format(clean_string))
    return ast.literal_eval(clean_string)


def get_stored_model(eye_loc):
    """exctract model representation from eye_loc_attr."""
    # eye_loc_attr = pm.Attribute('.'.join([eye_loc.name(), lib.EYE_LOC_ATTR]))
    return [
        string_as_dict(pm.Attribute('.'.join([eye_loc.name(), attr])).get())
        for attr in (lib.EYE_LOC_VAL_ATTR, lib.EYE_LOC_TYPE_ATTR)
    ]
