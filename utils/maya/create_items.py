import maya.cmds
import logging
from supa.tools.lib.py_tools.maya import display

SPACE = ' ' * 4


def create_transform():
    """
    Create a maya transform node at given coordinates or snap it on given
    reference item
    """
    transform = maya.cmds.createNode()
    return transform


def snap_item(item, reference_item=None, item_coordinates=None):
    if not item_coordinates and not reference_item:
        return False

    if item_coordinates:
        maya.cmds.xform()
        return True
    elif reference_item:
        return True


def create_item(
        item_type=None, name='', transform_reference=None, parent=None):
    item = None
    if item_type == 'locator':
        item = maya.cmds.spaceLocator(name=name)[0]
    else:
        raise TypeError("Unrecognized type '{}'".format(item_type))

    print "Created item: {}".format(item)
    if transform_reference:
        if maya.cmds.objExists(transform_reference):
            matrix = maya.cmds.xform(
                transform_reference, q=True, ws=True, matrix=True)
            maya.cmds.xform(item, ws=True, matrix=matrix)
    if parent:
        if maya.cmds.objExists(parent):
            maya.cmds.parent(item, parent)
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
    logging.info('locator: {}'.format(locator))
    return locator


def create_snapped_locators(add_frame=True):
    current_frame = ''
    if add_frame:
        current_frame = '_f{}'.format(int(maya.cmds.currentTime(q=True)))
    selected_transforms = maya.cmds.ls(sl=True, type='transform')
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
    logging.info('Created {} locator{}'.format(amount, 's' * plural))
    return locators
