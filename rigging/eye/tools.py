import logging
import pprint
import json
import pymel.core as pm
from smks_core.utils.maya import selection
from smks_core.utils.python import dict_tools
from smks_core.rigging import naming
from smks_core.rigging.naming_conventions import supamonks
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
    logging.info('Formatting value {} of type {}...'.format(value, type_name))
    standard_types = {
        'str': str,
        'float': float,
        'tuple': tuple,
        'list': list,
        'bool': bool,
    }
    pymel_types = {
        'double': pm.Attribute,
        'transform': pm.PyNode,
        'attribute': pm.Attribute,
        'joint': pm.nt.Joint
    }

    # naming_convention_types = naming.get_convention_type_dict()
    naming_convention_types = {
        'Supamonks': supamonks.Supamonks,
    }
    pprint.pprint(naming_convention_types)

    all_types = {}
    all_types.update(standard_types)
    all_types.update(pymel_types)
    all_types.update(naming_convention_types)

    correct_type = all_types.get(type_name)
    logging.info('{}correct_type: {}'.format(SPACE, correct_type))
    if correct_type is None:
        logging.info('{}returning None'.format(SPACE * 2))
        return None

    if correct_type in standard_types.values():
        logging.info('{}returning Standard Instance {}'.format(
            SPACE * 2, correct_type))
        return json.loads(value)
        # return correct_type(value)

    if correct_type in pymel_types.values():
        logging.info('{}returning Pymel Instance {}'.format(
            SPACE * 2, correct_type))
        value = ns + value if ns else value

        if not pm.objExists(value):
            return ''

        return correct_type(value)

    if correct_type in naming_convention_types.values():
        logging.info('correct_type: {}'.format(correct_type))
        # tmp_dict = naming.get_convention_type_dict()
        # pprint.pprint(tmp_dict)

        # naming_convention = tmp_dict.get(correct_type)
        naming_convention = naming_convention_types.get(correct_type)
        logging.info(
            'Found naming_convention type {} from correct_type {}'.format(
                naming_convention, correct_type))
        logging.info('{}returning NamingConvention {} ({})'.format(
            SPACE * 2, naming_convention, type(naming_convention)))
        return correct_type()

    raise RuntimeError(
        'Unable to determine any correct output from value {}'.format(value))


def _get_value_type(val):
    entry_types = {
        str: 'str',
        unicode: 'str',
        float: 'float',
        tuple: 'tuple',
        list: 'list',
        bool: 'bool',
        # pm.nt.Transform: 'Transform',
        # pm.Attribute: 'Attribute',
    }
    entry_types.update(naming.get_convention_name_dict())

    vtype = type(val)
    if val is None:
        vtype = 'None'
    elif type(val) in entry_types:
        vtype = entry_types.get(type(val))
    else:
        vtype = val.type()
    return vtype


def _get_safe_value(val):
    if val is None:
        return None
    safe_val = None
    while safe_val is None:
        try:
            safe_val = json.dumps(val)
            break
        except TypeError as e:
            logging.info(e)
        try:
            safe_val = val.name()
            break
        except (AttributeError, TypeError) as e:
            logging.info(e)
        try:
            safe_val = val.name
            break
        except AttributeError as e:
            logging.info(e)
        break

    if safe_val is None:
        raise RuntimeError(
            'Unable to determine a safe_val from val {} (type: {})'.format(
                val, type(val)))

    return safe_val
