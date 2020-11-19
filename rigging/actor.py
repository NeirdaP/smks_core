"""actor.py."""
import sys
import logging
# import maya.cmds as mc
import pymel.core as pm
from ..utils.maya import decorators, display
from ..pipe import tools, path_tools
from . import lib, create, rig_tools

SPACE = ' ' * 4


@decorators.undoable
def actorize(items, detect_size=True):
    """Create a position and traj anim controllers from selected items."""
    position = None
    anims = []

    # this value should be 3, for x, y, z
    vector_length = 3

    # default size
    size = 1.0
    if detect_size:
        logging.debug('{}Detecting size...'.format(SPACE))
        bbox = pm.exactWorldBoundingBox(items)
        logging.debug('{}bbox: {}'.format(SPACE * 2, bbox))

        sizes = [
            extreme[1] - extreme[0]
            for extreme in [
                bbox[axis_index:len(bbox):vector_length]
                for axis_index in range(vector_length)]]
        if sys.float_info.min < size < sys.float_info.max:
            size = max(sizes)

    logging.debug('size: {}'.format(size))
    controllers_dict = {
        'position': {'color': 'green'},
        'traj': {'shape': 'Arrow4'}
    }
    settings = ('position', 'traj')
    for part in settings:
        ctrl_dict = controllers_dict.get(part)
        shape_preset = ctrl_dict.get('shape', 'Square')
        color = ctrl_dict.get('color', 'yellow')
        name = '_'.join(['c', part, 'anim'])
        anim = create.create_item(
            shape_type='nurbsCurve',
            shape_preset=shape_preset,
            shape_direction=tuple(lib.ACTOR_DIRECTION),
            scale=(size,) * 3,
            name=name)
        display.set_color(anim, color)
        anim = pm.PyNode(anim)

        # Set anims color
        anims.append(anim)

    position, traj = anims

    position_null = rig_tools.add_null(position)
    pm.parent(traj, position)

    # Create msh_grp if needed
    msh_grp_name = 'msh_grp'
    if not pm.objExists(msh_grp_name):
        msh_grp = pm.createNode('transform', name='msh_grp')
    else:
        msh_grp = pm.PyNode(msh_grp_name)

    for item in items:
        if pm.lockNode(item, query=True)[0]:
            pm.lockNode(item, lock=False)

    for item in items:
        if item.name() != msh_grp.name():
            pm.parent(item, msh_grp)

    # Create anim_grp
    anim_grp = pm.createNode('transform', name='anim_grp')
    position_null = pm.parent(position_null, anim_grp)

    pm.parent(msh_grp, traj)

    logging.debug('{}Detecting asset from scene...'.format(SPACE))

    asset_name = path_tools.get_scene_info('asset')
    logging.debug('{}asset_name: {}'.format(SPACE * 2, asset_name))

    asset_type = path_tools.get_scene_info('asset_type')
    logging.debug('{}asset_type: {}'.format(SPACE * 2, asset_type))

    logging.debug('{}Adding vray_attrs...'.format(SPACE))
    tools.update_vray_attr(
        msh_grp, asset_name=asset_name, asset_type=asset_type)

    pm.sets(msh_grp, name='{}_BKSN'.format(asset_name))

    return position


def actorize_selection():
    """Create Position and traj controllers."""
    return actorize(pm.ls(sl=True))
