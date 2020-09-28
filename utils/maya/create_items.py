import maya.cmds as mc
import logging
from smks_core.utils.maya import display

SPACE = ' ' * 4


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
        item = mc.spaceLocator(name=name)[0]
    else:
        raise TypeError("Unrecognized type '{}'".format(item_type))

    print "Created item: {}".format(item)
    if transform_reference:
        if mc.objExists(transform_reference):
            matrix = mc.xform(
                transform_reference, q=True, ws=True, matrix=True)
            mc.xform(item, ws=True, matrix=matrix)
    if parent:
        if mc.objExists(parent):
            mc.parent(item, parent)
            print(
                "Parented item '{}' to parent '{}'".format(item, parent))
    logging.debug('item: {}'.format(item))
    return item


def create_locator(name='', transform_reference=None, parent=None):
    locator = create_item(
        item_type='locator',
        name=name,
        transform_reference=transform_reference,
        parent=parent)
    logging.debug('locator: {}'.format(locator))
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
    logging.debug('Created {} locator{}'.format(amount, 's' * plural))
    return locators


def create_system_grp(grp_name):
    if mc.objExists(grp_name):
        object_type = mc.objectType(grp_name)
        if object_type != 'transform':
            raise RuntimeError(
                'An item nammed "{}" already exists but is not of type '
                '"transform" as expected. Got type "{}" instead.'.format(
                    grp_name, object_type))
    else:
        grp_name = mc.createNode('transform', n=grp_name)
    return grp_name
