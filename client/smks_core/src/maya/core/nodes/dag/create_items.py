from maya import cmds
import pymel.core as pm
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.dag.utils import set_dag_nod_shape_color


def create_item(item_type=None, name='', transform_reference=None,
                parent=None):
    item = None
    if item_type == 'locator':
        item = pm.spaceLocator(name=name)
    else:
        raise TypeError("Unrecognized type '{}'".format(item_type))

    LOGGER.info("Created item: {}".format(item))
    if transform_reference:
        if pm.objExists(transform_reference):
            matrix = pm.xform(transform_reference, q=True, ws=True,
                              matrix=True)
            pm.xform(item, ws=True, matrix=matrix)
    if parent:
        if pm.objExists(parent):
            pm.parent(item, parent)
            print(f"Parented item '{item}' to parent '{parent}'")
    LOGGER.debug('item: {}'.format(item))
    return item


def create_locator(name='', transform_reference=None, parent=None):
    locator = create_item(item_type='locator', name=name,
                          transform_reference=transform_reference,
                          parent=parent)
    LOGGER.debug('locator: {}'.format(locator))
    return locator


def create_snapped_locators(add_frame=True):
    current_frame = ''
    if add_frame:
        current_frame = '_f{}'.format(int(cmds.currentTime(q=True)))
    selected_transforms = cmds.ls(sl=True, type='transform')
    locators = []
    if selected_transforms:
        for transform in selected_transforms:
            locator = create_locator(
                name='{}{}_loc'.format(transform, current_frame),
                transform_reference=transform,
                parent=None)
            set_dag_nod_shape_color(locator, 'yellow')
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
            raise RuntimeError(f'Existing item "{system_grp}" is of type '
                               f'"{system_grp.type()}". "transform" expected.')

    return system_grp
