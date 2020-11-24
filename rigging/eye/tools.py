import logging
# import pymel.core as pm
from smks_core.utils.maya import selection
from . import lib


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
