"""actor.py."""
import sys
import logging
import maya.cmds
from ..utils.maya import display
from ..pipe import tools, path_tools
from . import lib, create, rig_tools



SPACE = ' ' * 4


def actorize(items, detect_size=True, add_username=False):
    """Create a position and traj anim controllers from selected items."""
    maya.cmds.undoInfo(openChunk=True)
    position = None
    try:
        logger = logging.getLogger("smks_core.rigging")
        logger.setLevel(logging.INFO)
        anims = []

        # this value should be 3, for x, y, z
        vector_length = 3

        # default size
        size = 1.0
        if detect_size:
            logger.debug('{}Detecting size...'.format(SPACE))
            bbox = maya.cmds.exactWorldBoundingBox(items)
            logger.debug('{}bbox: {}'.format(SPACE * 2, bbox))

            sizes = [
                extreme[1] - extreme[0]
                for extreme in [
                    bbox[axis_index:len(bbox):vector_length]
                    for axis_index in range(vector_length)]]
            if sys.float_info.min < size < sys.float_info.max:
                size = max(sizes)

        logger.debug('size: {}'.format(size))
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

            # Set anims color
            display.set_color(anim, color)
            anims.append(anim)

        position, traj = anims

        position_null, position = rig_tools.add_null(position)
        traj = maya.cmds.parent(traj, position)

        # Create msh_grp
        msh_grp = maya.cmds.createNode('transform', name='msh_grp')
        for item in items:
            if maya.cmds.lockNode(item, query=True)[0]:
                maya.cmds.lockNode(item, lock=False)
        maya.cmds.parent(items, msh_grp)

        # Create anim_grp
        anim_grp = maya.cmds.createNode('transform', name='anim_grp')
        position_null = maya.cmds.parent(position_null, anim_grp)

        msh_grp = maya.cmds.parent(msh_grp, traj)[0]

        logger.debug('{}Detecting asset from scene...'.format(SPACE))
        asset = path_tools.get_scene_info('asset')
        logger.debug('{}asset: {}'.format(SPACE * 2, asset))

        logger.debug('{}Adding vray_attrs...'.format(SPACE))
        tools.update_vray_attr(msh_grp, asset, add_username=add_username)

        maya.cmds.sets(msh_grp, name='{}_BKSN'.format(asset))

    finally:
        maya.cmds.undoInfo(closeChunk=True)

    return position


def actorize_selection():
    """Create Position and traj controllers."""
    return actorize(maya.cmds.ls(sl=True))
