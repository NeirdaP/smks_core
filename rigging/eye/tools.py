import logging
# import pprint
import pymel.core as pm
from smks_core.utils.maya import selection
from smks_core.utils.python import dict_tools
from . import lib


SPACE = ' ' * 4


def ctrl_property(name, val=None):
    """
    Add a settable property on controller

    :return: class property
    :rtype: property
    """
    logging.debug('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)

    if val is not None:
        @pro.setter
        def pro(self, val):
            setattr(self.controller, name, val)
    logging.debug('Returning pro: {}'.format(pro))
    return pro


def model_property(name, val=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        logging.debug('Getting {} val...'.format(name))
        return self.model.get(name)

    if val is not None:
        @pro.setter
        def pro(self, val):
            self.model.set(name, val)
            # pprint.pprint(self.model.type_data)
    return pro


def custom_property(name, val=None):
    @property
    def pro(self):
        logging.debug('Getting {} val...'.format(name))
        return self.controller.model.get(name)

    if val is not None:
        @pro.setter
        def pro(self, val):
            self.controller.model.set(name, val)
    return pro


def mtype_property(name):
    @property
    def pro(self):
        logging.debug('Getting {} type...'.format(name))
        return self.model.type_data.get(name)


def get_selected_eye_locs():
    """
    Get Selected Eye Locs

    :return: list of selected pymel Transforms [pm.Transform, pm.Transform]
    :rtype: list
    """
    eye_locs = []
    selected_items = selection.get_selected_transforms()
    logging.info('selected_items: {}'.format(selected_items))
    for item in selected_items:
        logging.info('{}- {}'.format(SPACE, item.name()))
        logging.info('{}attr:'.format(SPACE * 2))
        for attr in item.listAttr(ud=True):
            logging.info('{}- {}'.format(SPACE * 3, attr.attrName()))
            if lib.EYE_LOC_ATTR in attr.attrName() and item not in eye_locs:
                eye_locs.append(item)
    logging.info('eye_locs: {}'.format(eye_locs))
    for eye_loc in eye_locs:
        logging.info('{}- {}'.format(SPACE, eye_loc))
    return eye_locs


def get_stored_model(eye_loc):
    """
    extract model representation from eye_loc_attr.

    :return: stored model representation from an eye locator [{}]
    :rtype: list
    """
    # eye_loc_attr = pm.Attribute('.'.join([eye_loc.name(), lib.EYE_LOC_ATTR]))
    return [
        dict_tools.string_as_dict(pm.Attribute(
            '.'.join([eye_loc.name(), attr])).get())
        for attr in (lib.EYE_LOC_VAL_ATTR, lib.EYE_LOC_TYPE_ATTR)
    ]


def format_value(value, type_name, ns=''):
    types = {
        'str': str,
        'float': float,
        'tuple': tuple,
        'list': list,
        'bool': bool,
        'double': pm.Attribute,
        'transform': pm.PyNode,
        'attribute': pm.Attribute
    }
    correct_type = types.get(type_name)
    logging.debug('correct_type: {}'.format(correct_type))
    if correct_type is None:
        return None
    elif correct_type in (pm.PyNode, pm.Attribute):
        value = ns + value if ns else value

    return correct_type(value)
