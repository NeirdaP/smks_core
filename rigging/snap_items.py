import logging
import pprint
import traceback
import maya.cmds
from smks_core.utils.maya import xforms, shapes
from ..utils.maya import lib


SPACE = ' ' * 4


def snap_items(items_to_snap=[], target_items=[]):

    maya.cmds.undoInfo(openChunk=True)

    try:
        if not target_items or not items_to_snap:
            logging.error('Check inputs')
            return False

        logging.debug('items_to_snap:')
        for item in items_to_snap:
            logging.debug('{}- {}'.format(SPACE, item))

        logging.debug('target_items:')
        for item in target_items:
            logging.debug('{}- {}'.format(SPACE, item))

        # Get target settings
        settings = {'ws': True}
        targets = []
        transform_item_types = list(lib.TRANSFORM_TYPES)
        transform_item_types.append('locator')
        object_type = maya.cmds.objectType(target_items[0])
        if len(target_items) == 1 and object_type in transform_item_types:
            settings['matrix'] = maya.cmds.xform(
                target_items, q=True, ws=True, matrix=True)
            targets = list(target_items)
        else:
            atomic_components = shapes.get_atomic_components(target_items)
            logging.debug(
                '{}atomic_components ({}):'.format(
                    SPACE, len(atomic_components)))
            for component in atomic_components:
                logging.debug('{}- {}'.format(SPACE, component))

            settings['translation'] = xforms.get_pivots_center(
                atomic_components)
            targets = list(atomic_components)

        logging.debug('settings:')
        pprint.pprint(settings)

        logging.debug('targets:')
        for target in targets:
            logging.debug('{}- {}'.format(SPACE, target))

        # Snap items
        for item in items_to_snap:
            logging.debug(
                '{}Snapping item {} at the center of {} targets...'.format(
                    SPACE, item, len(targets)))
            maya.cmds.xform(item, **settings)
    except Exception:
        traceback.print_exc()

    maya.cmds.undoInfo(closeChunk=True)


def get_name_without_suffix(name, suffix):
    index = name.find(suffix)
    logging.debug('index: {}'.format(index))
    if index > -1:
        logging.debug(name[:index])
        return name[:index]
    else:
        logging.warning(
            "Unable to find suffix '{}' in string '{}'".format(suffix, name))
        return name


def constraint_snap(item_to_snap, target_item, delete_const=True):
    p_const = maya.cmds.parentConstraint(target_item, item_to_snap)
    if delete_const:
        maya.cmds.delete(p_const)


def get_matching_target_item(item, target_suffix='_new_loc'):
    logging.debug('{}Looking for a target_item...'.format(SPACE * 2))
    target_item = item + target_suffix
    logging.debug('{}target_item: {}'.format(SPACE * 3, target_item))
    return target_item


def get_matching_item_to_snap(item, target_suffix='_new_loc'):
    logging.debug(
        '{}Looking for an item_to_snap...'.format(SPACE * 2))
    item_to_snap = get_name_without_suffix(item, target_suffix)
    return item_to_snap


def snap_by_name_pattern(
        target_suffix='_new_loc',
        selected_targets=True,
        constraint=False,
        force_unlock=False,
        delete_const=True):

    maya.cmds.undoInfo(openChunk=True)
    try:
        selected_items = maya.cmds.ls(sl=True)
        logging.debug('{} selected_items...'.format(len(selected_items)))

        snapped_couples = []
        attrs_to_relock = []
        for item in selected_items:
            logging.debug('{}- {}'.format(SPACE, item))
            if selected_targets:
                target_item = str(item)
                item_to_snap = get_matching_item_to_snap(
                    target_item, target_suffix=target_suffix)
            else:
                item_to_snap = str(item)
                target_item = get_matching_target_item(
                    item_to_snap, target_suffix=target_suffix)
            logging.debug('{}item_to_snap: {}'.format(SPACE * 2, item_to_snap))
            logging.debug('{}target_item: {}'.format(SPACE * 2, target_item))

            if not maya.cmds.objExists(item_to_snap):
                logging.warning("item_to_snap '{}'' does not exist.")
            if not maya.cmds.objExists(target_item):
                logging.warning("target_item '{}'' does not exist.")

            locked = False
            for attr in lib.XFORM_ATTRIBUTES:
                attribute = '.'.join([item_to_snap, attr])
                if maya.cmds.getAttr(attribute, lock=True):
                    logging.debug('attribute {} is locked'.format(attribute))
                    if not force_unlock:
                        locked = True
                    else:
                        maya.cmds.setAttr(attribute, lock=False)
                        attrs_to_relock.append(attribute)

            if locked:
                logging.warning(
                    'Item {} has locked xform attributes and will be skipped. '
                    'Use flag force_unlock if you want to snap locked items.')
                continue
            else:
                if constraint:
                    constraint_snap(
                        item_to_snap, target_item, delete_const=delete_const)
                else:
                    snap_items(
                        items_to_snap=[item_to_snap],
                        target_items=[target_item])
                snapped_couples.append([item_to_snap, target_item])

        for item_to_snap, target_item in snapped_couples:
            m1 = maya.cmds.xform(item_to_snap, q=True, ws=True, matrix=True)
            m2 = maya.cmds.xform(target_item, q=True, ws=True, matrix=True)
            logging.debug('')
            logging.debug('-' * 80)
            logging.debug('item_to_snap: {}'.format(m1))
            logging.debug('target_item : {}'.format(m2))
            logging.debug('-' * 80)
            for i, (a, b) in enumerate(zip(m1, m2)):
                tolerance = 0.0001
                if not -tolerance < a - b < tolerance:
                    logging.debug(
                        'Snap failed on couple: {1}.{0} - {2}.{0}'.format(
                            i, item_to_snap, target_item))

        for attr in attrs_to_relock:
            maya.cmds.setAttr(attr, lock=True)
    finally:
        maya.cmds.undoInfo(closeChunk=True)
    logging.debug('Snap done.')
