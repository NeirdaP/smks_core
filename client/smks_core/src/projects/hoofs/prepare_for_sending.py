from smks_core.src.smks_utils.logging import LOGGER
import maya.cmds


def run():
    logger = LOGGER.getLogger()

    logger.info('Preparing scene for sending...')
    maya.cmds.undoInfo(openChunk=True)
    skin_joints = maya.cmds.ls(type='joint')
    for joint in skin_joints:
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                maya.cmds.setAttr(
                    '{}.{}{}'.format((joint, channel, axis)), lock=False)
    maya.cmds.parent(skin_joints, 'skin_grp')
    maya.cmds.undoInfo(closeChunk=True)

    return
