from smks_core.utils.maya import selection
from smks_core.logging import LOGGER, SPACE
from smks_core.rigging import model_loc
# from . import lib

# BALISE = '=' * 80
# SPACE = ' ' * 4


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
            LOGGER.info('self.eye_loc: {} ({})'.format(
                self.eye_loc, type(self.eye_loc)))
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


def get_selected_eye_locs():
    """
    Get Selected Eye Locs

    :return: list of selected pymel Transforms [pm.Transform, pm.Transform]
    :rtype: list
    """
    eye_locs = []
    selected_items = selection.get_selected_transforms()
    LOGGER.info('selected_items: {}'.format(selected_items))

    model_locs = model_loc.list_model_locs()
    LOGGER.info('model_locs: {}'.format(model_locs))
    eye_locs = [_ for _ in model_locs if _ in selected_items]
    LOGGER.info(
        'Found {} eye_locs from {} selected_items and {} model_locs'.format(
            len(eye_locs), len(selected_items), len(model_locs)))

    # for item in selected_items:
    #     LOGGER.info('{}- {}'.format(SPACE, item.name()))
    #     LOGGER.info('{}attr:'.format(SPACE * 2))
    #     for attr in item.listAttr(ud=True):
    #         LOGGER.info('{}- {}'.format(SPACE * 3, attr.attrName()))
    #         if lib.EYE_LOC_ATTR in attr.attrName() and item not in eye_locs:
    #             eye_locs.append(item)
    LOGGER.info('eye_locs: {}'.format(eye_locs))
    for eye_loc in eye_locs:
        LOGGER.info('{}- {}'.format(SPACE, eye_loc, type(eye_loc)))
    return eye_locs
