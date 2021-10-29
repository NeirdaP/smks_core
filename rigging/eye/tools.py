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
        return self._get_model_attr(name)

    if val is None:
        @pro.setter
        def pro(self, val):
            self._del_model_attr(name, val)
    else:
        @pro.setter
        def pro(self, val):
            self._set_model_attr(name, val)
            # pprint.pprint(self.model.type_data)
    return pro


# def custom_property(name, val=None):
#     @property
#     def pro(self):
#         logging.debug('Getting {} val...'.format(name))
#         return self.controller.model.get(name)

#     if val is not None:
#         @pro.setter
#         def pro(self, val):
#             self.controller.model.set(name, val)
#     return pro


# def mtype_property(name):
#     @property
#     def pro(self):
#         logging.debug('Getting {} type...'.format(name))
#         return self.model.type_data.get(name)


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


def get_model_from_loc(eye_loc):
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


def format_value(input_value, type_name, ns='', indent=0):
    logging.info('{}Formatting value {} of type {}...'.format(
        SPACE * indent, input_value, type_name))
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
    for key, value in naming_convention_types.iteritems():
        logging.info('{}- {}: {}'.format(SPACE * (indent + 1), key, value))

    all_types = {}
    all_types.update(standard_types)
    all_types.update(pymel_types)
    all_types.update(naming_convention_types)

    logging.info('{}Getting correct_type from type_name \'{}\'...'.format(
        SPACE * (indent + 1), type_name))
    correct_type = all_types.get(type_name)
    logging.info('{}correct_type: {}'.format(
        SPACE * (indent + 2), correct_type))

    # return_value = None
    if correct_type is None:
        logging.info('{}Returning None.'.format(SPACE * (indent + 3)))
        return None

    if correct_type in naming_convention_types.values():
        logging.info(
            '{}correct_type is in naming_convention_types.values()'.format(
                SPACE * (indent + 3)))
        # tmp_dict = naming.get_convention_type_dict()
        # pprint.pprint(tmp_dict)

        # naming_convention = tmp_dict.get(correct_type)
        naming_convention = naming_convention_types.get(type_name)
        logging.info(
            '{}Found naming_convention type {} from correct_type {}'.format(
                SPACE * (indent * 4), naming_convention, correct_type))
        logging.info('{}Returning NamingConvention {} (type: {})'.format(
            SPACE * 5, naming_convention, type(naming_convention)))
        return correct_type

    if correct_type in standard_types.values():
        logging.info('{}Returning Standard Instance {}'.format(
            SPACE * (indent + 3), correct_type))
        # return_value = json.loads(value)
        return correct_type(input_value)

    if correct_type in pymel_types.values():
        logging.info('{}returning Pymel Instance {}'.format(
            SPACE * (indent + 2), correct_type))
        valid_pynel_instance = None
        for val in (input_value, ns + input_value):
            try:
                valid_pynel_instance = pm.PyNode(val)
            except pm.MayaNodeError as e:
                logging.warning(e.message)

        if valid_pynel_instance is None:
            logging.error(
                'Unable to return a valid pymel instance from: {} (ns: {})'
                .format(input_value, ns))
            # return_value = ''
        return correct_type(input_value)

    # if value is not None and return_value is None:
    #     raise ValueError(
    #         'Got {} as input, and {} as output.'.format(
    #             value, return_value))

    # logging.info(
    #     '{}return_value: \'{}\''.format(SPACE * (indent + 1), return_value))
    # return return_value

    raise RuntimeError(
        'Unable to determine any correct output from value {}'.format(value))


def _get_value_type(val, indent=0):
    logging.info('{}Getting value type...'.format(SPACE * indent, val))
    logging.info('{}val: {}'.format(SPACE * (indent + 1), val))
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

    # Catch naming convention instance
    convention_name_dict = naming.get_convention_name_dict()
    logging.info('{}convention_name_dict:'.format(SPACE * (indent + 1)))
    for key, value in convention_name_dict.iteritems():
        logging.info('{}{}: {}'.format(SPACE * (indent + 2), key, value))

    if val in convention_name_dict:
        return convention_name_dict.get(val)

    # entry_types.update(convention_name_dict)

    logging.info('{}entry_types:'.format(SPACE * (indent + 1)))
    for key, value in entry_types.iteritems():
        logging.info('{}- {}: {}'.format(SPACE * (indent + 2), key, value))

    vtype = type(val)
    logging.info('{}vtype: {}'.format(SPACE * (indent + 1), vtype))
    if val is None:
        logging.info('{}val is {}'.format(SPACE * (indent + 2), val))
        vtype = 'None'

    if vtype in entry_types.keys():
        logging.info('{}vtype is in {}'.format(
            SPACE * (indent + 2), entry_types))
        vtype = entry_types.get(vtype)
    else:
        logging.info('{}vtype is not in {}'.format(
            SPACE * (indent + 2), entry_types))
        vtype = val.type()

    logging.info('{}Returning vtype: {}'.format(SPACE * (indent + 1), vtype))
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
