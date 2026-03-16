# Standard Libraries
import os

# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER


def get_script_job_cmd(fixed_path, color_switch_attr, vray_user_attr):
    """
    :return: mel command to create a new scriptJob
    :rtype: string
    """
    script_job_cmd = 'source "{}";\n'.format(fixed_path)
    # script_job_cmd += (
    #     'scriptJob -attributeChange '
    #     '{0} "color_switch_callback(\\"{0}\\", \\"{1}\\")";'
    #     .format(color_switch_attr, vray_user_attr)
    # )
    script_job_cmd += (
        '"color_switch_callback(\\"{0}\\", \\"{1}\\")";'
        .format(color_switch_attr, vray_user_attr)
    )

    LOGGER.info('script_job_cmd: {}'.format(script_job_cmd))
    return script_job_cmd


def set_script_node(color_switch_attr, vray_user_attr):
    """
    Create a Maya scriptNode that is run during scene Open/Close event
    This scriptNode sets up a scriptJob on a given color_switch_attr through a
    string of an executable mel command
    :return: script node name
    :rtype: string
    """

    # Get tool path
    path = os.path.join(
        'P:', os.path.sep, 'KABARET_PROJECTS', 'Royale', 'TOOLS', 'MAYA',
        'SCRIPTS', 'lib.mel')
    LOGGER.info('path: {}'.format(path))
    fixed_path = path.replace('\\', '/')
    LOGGER.info('fixed_path: {}'.format(fixed_path))

    # Get scriptJob Mel command
    script_job_cmd = get_script_job_cmd(
        fixed_path, color_switch_attr, vray_user_attr)
    cmds.scriptJob(killAll=True)

    # Create scriptNode
    script_node_id = cmds.scriptNode(
        scriptType=1, beforeScript=script_job_cmd, n='color_switch_scriptNode')
    LOGGER.info('Created new scriptNode (id): {}'.format(script_node_id))
    return script_node_id
