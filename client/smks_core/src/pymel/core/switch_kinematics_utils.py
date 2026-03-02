# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, get_, Indent

# Core - Maya
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.rigging.switch_kinematics import (
    check_foot_attributes, display_message, get_side, get_limb, get_basename,
    get_switch_attr)
from smks_core.src.pymel.automonk.utils import snap_items, get_items_to_snap

# Core - Pymel
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item
from smks_core.src.pymel.core.naming_utils import get_namespace

def switch_kinematics(switch_anim,
                      naming_convention=DEFAULT_NAMING_CONVENTION):
    """
    Switch Given Switch Anim Controller Kinematics state
    :param switch_anim: PyMel Transform of an Anim Switch Controller
    :param naming_convention: naming_convention
    """
    import logging
    LOGGER.setLevel(logging.DEBUG)

    # Get Switch item
    switch_anim = get_pymel_item(switch_anim)
    LOGGER.debug(f"{get_(0)}switching kinematics on: '{switch_anim}'...")

    # Get Switch attribute, namespace, side, limbs and limb_increment
    switch_attr, namespace, side, limb, limb_increment = get_limb_parts(
        switch_anim, indent=2)

    # Get items to snap and kinematics_mode
    items_to_snap, kinematics_mode = get_items_to_snap(
        switch_attr, namespace, side, limb, limb_increment, indent=2)

    # if limbs is a leg, check reverse foot attributes
    if 'leg' in limb:
        check_foot_attributes(
            namespace, side, limb_increment,
            naming_convention=naming_convention, indent=1)

    # snap each item in items_to_snap to their snap_target
    snap_items(items_to_snap, switch_attr)

    # display message at the end
    display_message(side, limb, limb_increment, kinematics_mode)


def get_switch_anim(item, indent=0):
    ind = Indent(indent)

    namespace = get_namespace(item)

    if pm.objExists('{}.ik'.format(item)):
        switch_anim = get_pymel_item(item)
    else:
        LOGGER.warning(
            "{}item '{}' doesn't have any 'ik' attribute. Looking "
            "for associated switch_anim...".format(ind.nt(3), item))

        # side = item_short_name.split('_')[0]
        side = get_side(item)
        # limbs = item_short_name.split('_')[1]
        limb = get_limb(item)

        limb_increment = ''.join(
            character for character in limb if character.isdigit())
        limb_pure = ''.join([i for i in limb if not i.isdigit()])

        # LOGGER.debug('{}side: {}'.format(ind.nt(1), side))
        # LOGGER.debug('{}limbs: {}'.format(ind.nt(1), limbs))
        LOGGER.debug(
            '{}limb_increment: {}\n'.format(ind.nt(1), limb_increment))

        basename = get_basename(namespace, side, limb, limb_increment)

        switch_anim_name_template = ('{}_switch_anim'.format(basename))
        alt_limb = ''
        if limb_pure == 'foot':
            alt_limb = 'leg'
        elif limb_pure == 'hand':
            alt_limb = 'arm'
        else:
            LOGGER.debug(
                "{}Error: No alt_limb could be found...".format(ind.nt(4)))
        LOGGER.info('alt_limb: {}'.format(alt_limb))

        alt_switch_anim_name_template = '{}_switch_anim'.format(basename)
        alt_switch_attr = '{}.ik'.format(alt_switch_anim_name_template)

        switch_anims = []
        if pm.objExists('{}.ik'.format(switch_anim_name_template)):
            switch_anims = pm.ls(switch_anim_name_template, sn=True)
        elif pm.objExists(alt_switch_attr):
            switch_anims = pm.ls(
                alt_switch_anim_name_template, sn=True)

        if not switch_anims:
            raise NameError(
                'No switch_anim could be identified from "{}"'.format(
                    basename))
        if len(switch_anims) > 1:
            raise NameError(
                'Mode than 1 switch_anim ({}) has been identified: {}'.format(
                    len(switch_anims), switch_anims))
        switch_anim = switch_anims[0]

    return switch_anim


def switch_kinematics_on_selected(indent=0):
    """
    Switch Kinematics on selection
    """
    ind = Indent(indent)
    selection = pm.ls(sl=True)

    for item in selection:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))
        switch_anim = get_switch_anim(item, indent=2)
        switch_kinematics(switch_anim, indent=2)


def get_limb_parts(switch_anim, indent=0):
    ind = Indent(indent)
    switch_attr = get_switch_attr(switch_anim, indent=indent)
    namespace = get_namespace(switch_anim)
    side = get_side(switch_anim, indent=indent)
    limb = get_limb(switch_anim, indent=indent)

    limb_increment = ''.join(_ for _ in limb if _.isdigit())
    LOGGER.debug('limb_increment: {}\n'.format(ind.nt(), limb_increment))
    return switch_attr, namespace, side, limb, limb_increment
