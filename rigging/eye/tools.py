# import json
# import pymel.core as pm
from smks_core.utils.maya import selection
# from smks_core.utils.python import dict_tools
from smks_core.logging import LOGGER
# from smks_core.rigging import naming
# from smks_core.rigging.naming_conventions import supamonks
from . import lib

BALISE = '=' * 80
SPACE = ' ' * 4


def ctrl_property(name, val=None):
    """
    Add a settable property on controller

    :return: class property
    :rtype: property
    """
    LOGGER.debug('Adding property: {}...'.format(name))

    @property
    def pro(self):
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)
    LOGGER.debug('Returning pro: {}'.format(pro))
    return pro


def model_property(name, val=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        LOGGER.debug('Getting {} ({}) val...'.format(name, type(name)))
        if not self.eye_loc:
            raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
        return self.eye_loc.get_value(name)
        # return self.eye_loc.get_unserialized_value(name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning('Setting {} ({}) to None.'.format(name, type(name)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            self.eye_loc.set_value(name, val)
    else:
        @pro.setter
        def pro(self, val):
            LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
                name, type(name), val, type(val)))
            LOGGER.debug('self.eye_loc: {} ({})'.format(
                self.eye_loc, type(self.eye_loc)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            self.eye_loc.set_value(name, val)

            LOGGER.debug('Getting output_val back...')
            output_val = self.eye_loc.get_value(name)
            LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
            # pprint.pprint(self.model.type_data)
    return pro


# def model_property_old(name, val=None):
#     """
#     Add a settable property on model

#     :return: class property
#     :rtype: property
#     """
#     @property
#     def pro(self):
#         LOGGER.debug('Getting {} val...'.format(name))
#         return self._get_model_attr(name)

#     if val is None:
#         @pro.setter
#         def pro(self, val):
#             self._del_model_attr(name, val)
#     else:
#         @pro.setter
#         def pro(self, val):
#             self._set_model_attr(name, val)
#             # pprint.pprint(self.model.type_data)
#     return pro


# def custom_property(name, val=None):
#     @property
#     def pro(self):
#         LOGGER.debug('Getting {} val...'.format(name))
#         return self.controller.model.get(name)

#     if val is not None:
#         @pro.setter
#         def pro(self, val):
#             self.controller.model.set(name, val)
#     return pro


# def mtype_property(name):
#     @property
#     def pro(self):
#         LOGGER.debug('Getting {} type...'.format(name))
#         return self.model.type_data.get(name)


def get_selected_eye_locs():
    """
    Get Selected Eye Locs

    :return: list of selected pymel Transforms [pm.Transform, pm.Transform]
    :rtype: list
    """
    eye_locs = []
    selected_items = selection.get_selected_transforms()
    LOGGER.info('selected_items: {}'.format(selected_items))
    for item in selected_items:
        LOGGER.info('{}- {}'.format(SPACE, item.name()))
        LOGGER.info('{}attr:'.format(SPACE * 2))
        for attr in item.listAttr(ud=True):
            LOGGER.info('{}- {}'.format(SPACE * 3, attr.attrName()))
            if lib.EYE_LOC_ATTR in attr.attrName() and item not in eye_locs:
                eye_locs.append(item)
    LOGGER.info('eye_locs: {}'.format(eye_locs))
    for eye_loc in eye_locs:
        LOGGER.info('{}- {}'.format(SPACE, eye_loc))
    return eye_locs


def get_model_from_loc(eye_loc):
    """
    extract model representation from eye_loc_attr.

    :return: stored model representation from an eye locator [{}]
    :rtype: list
    """
    raise RuntimeError(
        'Deprecated, use model_loc.ModelLoc.get_model() method'
        ' instead')
    # # eye_loc_attr = pm.Attribute('.'.join([eye_loc.name(), lib.EYE_LOC_ATTR]))
    # return [
    #     dict_tools.string_as_dict(pm.Attribute(
    #         '.'.join([eye_loc.name(), attr])).get())
    #     for attr in (lib.EYE_LOC_VAL_ATTR, lib.EYE_LOC_TYPE_ATTR)
    # ]


# def format_value(input_value, type_name, ns='', indent=0):
#     LOGGER.debug(BALISE)
#     LOGGER.debug('{}Formatting value {} of type {}...'.format(
#         SPACE * indent, input_value, type_name))
#     standard_types = {
#         'str': str,
#         'float': float,
#         'tuple': tuple,
#         'list': list,
#         'bool': bool,
#     }
#     pymel_types = {
#         'double': pm.Attribute,
#         'transform': pm.PyNode,
#         'attribute': pm.Attribute,
#         'joint': pm.nt.Joint
#     }

#     # naming_convention_types = naming.get_convention_type_dict()
#     naming_convention_types = {
#         'Supamonks': supamonks.Supamonks,
#     }
#     for key, value in naming_convention_types.iteritems():
#         LOGGER.debug('{}- {}: {}'.format(SPACE * (indent + 1), key, value))

#     all_types = {}
#     all_types.update(standard_types)
#     all_types.update(pymel_types)
#     all_types.update(naming_convention_types)

#     LOGGER.debug('{}Getting correct_type from type_name \'{}\'...'.format(
#         SPACE * (indent + 1), type_name))
#     correct_type = all_types.get(type_name)
#     LOGGER.debug('{}correct_type: {}'.format(
#         SPACE * (indent + 2), correct_type))

#     # return_value = None
#     if correct_type is None:
#         LOGGER.debug('{}Returning None.'.format(SPACE * (indent + 3)))
#         return None

#     if correct_type in naming_convention_types.values():
#         LOGGER.debug(
#             '{}correct_type is in naming_convention_types.values()'.format(
#                 SPACE * (indent + 3)))
#         # tmp_dict = naming.get_convention_type_dict()
#         # pprint.pprint(tmp_dict)

#         # naming_convention = tmp_dict.get(correct_type)
#         naming_convention = naming_convention_types.get(type_name)
#         LOGGER.debug(
#             '{}Found naming_convention type {} from correct_type {}'.format(
#                 SPACE * (indent * 4), naming_convention, correct_type))
#         LOGGER.debug('{}Returning NamingConvention {} (type: {})'.format(
#             SPACE * 5, naming_convention, type(naming_convention)))
#         return correct_type

#     if correct_type in standard_types.values():
#         LOGGER.debug('{}Returning Standard Instance {}'.format(
#             SPACE * (indent + 3), correct_type))
#         # return_value = json.loads(value)
#         return correct_type(input_value)

#     if correct_type in pymel_types.values():
#         LOGGER.debug('{}returning Pymel Instance from {}...'.format(
#             SPACE * (indent + 2), correct_type))
#         valid_pymel_instance = None
#         for val in (input_value, ns + input_value):
#             LOGGER.debug('val: {} ({})'.format(val, type(val)))
#             try:
#                 valid_pymel_instance = pm.PyNode(val)
#                 LOGGER.debug('valid_pymel_instance: {}'.format(
#                     valid_pymel_instance))
#             except (pm.MayaNodeError, pm.MayaAttributeError) as e:
#                 LOGGER.error('Failed to cast a Pymel Instance from {}'.format(
#                     val))
#                 LOGGER.warning(e.message)

#         if valid_pymel_instance is None:
#             LOGGER.error(
#                 'Unable to return a valid pymel instance from: {} (ns: {})'
#                 .format(input_value, ns))
#             # return_value = ''
#         # return correct_type(input_value)
#         return valid_pymel_instance

#     # if value is not None and return_value is None:
#     #     raise ValueError(
#     #         'Got {} as input, and {} as output.'.format(
#     #             value, return_value))

#     # LOGGER.info(
#     #     '{}return_value: \'{}\''.format(SPACE * (indent + 1), return_value))
#     # return return_value

#     raise RuntimeError(
#         'Unable to determine any correct output from value {}'.format(value))


def _get_value_type(val, indent=0):
    raise RuntimeError(
        'Deprecated, use model_loc.ModelLoc._get_type_from_value() method'
        ' instead')


# def _get_safe_value(val):
#     if val is None:
#         return None
#     safe_val = None
#     while safe_val is None:
#         try:
#             safe_val = json.dumps(val)
#             break
#         except TypeError as e:
#             LOGGER.info(e)
#         try:
#             safe_val = val.name()
#             break
#         except (AttributeError, TypeError) as e:
#             LOGGER.info(e)
#         try:
#             safe_val = val.name
#             break
#         except AttributeError as e:
#             LOGGER.info(e)
#         break

#     if safe_val is None:
#         raise RuntimeError(
#             'Unable to determine a safe_val from val {} (type: {})'.format(
#                 val, type(val)))

#     return safe_val
