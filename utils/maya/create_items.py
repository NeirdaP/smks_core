import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.python import logging_tools
from smks_core.utils.maya import display

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def create_transform():
    """
    Create a maya transform node at given coordinates or snap it on given
    reference item
    """
    transform = mc.createNode()
    return transform


def snap_item(item, reference_item=None, item_coordinates=None):
    if not item_coordinates and not reference_item:
        return False

    if item_coordinates:
        mc.xform()
        return True
    elif reference_item:
        return True


def create_item(
        item_type=None, name='', transform_reference=None, parent=None):
    item = None
    if item_type == 'locator':
        item = pm.spaceLocator(name=name)
    else:
        raise TypeError("Unrecognized type '{}'".format(item_type))

    print "Created item: {}".format(item)
    if transform_reference:
        if pm.objExists(transform_reference):
            matrix = pm.xform(
                transform_reference, q=True, ws=True, matrix=True)
            pm.xform(item, ws=True, matrix=matrix)
    if parent:
        if pm.objExists(parent):
            pm.parent(item, parent)
            print(
                "Parented item '{}' to parent '{}'".format(item, parent))
    LOGGER.debug('item: {}'.format(item))
    return item


def create_locator(name='', transform_reference=None, parent=None):
    locator = create_item(
        item_type='locator',
        name=name,
        transform_reference=transform_reference,
        parent=parent)
    LOGGER.debug('locator: {}'.format(locator))
    return locator


def create_snapped_locators(add_frame=True):
    current_frame = ''
    if add_frame:
        current_frame = '_f{}'.format(int(mc.currentTime(q=True)))
    selected_transforms = mc.ls(sl=True, type='transform')
    locators = []
    if selected_transforms:
        for transform in selected_transforms:
            locator = create_locator(
                name='{}{}_loc'.format(transform, current_frame),
                transform_reference=transform,
                parent=None)
            display.set_color(locator, 'yellow')
            locators.append(locator)
    plural = False
    amount = len(locators)
    if amount > 1:
        plural = True
    LOGGER.debug('Created {} locator{}'.format(amount, 's' * plural))
    return locators


def create_system_grp(grp_name):
    if not pm.objExists(grp_name):
        system_grp = pm.createNode('transform', n=grp_name)
    else:
        system_grp = pm.PyNode(grp_name)
        if system_grp.type() != 'transform':
            raise RuntimeError(
                'Existing item "{}" is of type "{}". "transform" expected.'
                .format(system_grp, system_grp.type()))

    return system_grp
