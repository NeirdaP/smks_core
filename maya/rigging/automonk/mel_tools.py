import os
from maya import mel

import smks_core.maya.paths
from smks_core.pipe import path_tools
from smks_core.logging import LOGGER


def get_am_src():
    import supa
    supa_file_path = os.path.dirname(supa.__file__)
    am_src_path = os.path.join(
        supa_file_path, 'lib', 'mel_tools', 'am', 'amSrc.mel')

    maya_am_src_path = smks_core.maya.paths.get_maya_path(am_src_path)
    return maya_am_src_path


def run_am_src():
    am_scr_path = get_am_src()
    LOGGER.info('Sourcing {}...'.format(am_scr_path))
    mel.eval('source \"{}\";'.format(am_scr_path))


def source_mel(file, ):
    try:
        mel.eval('amSrc(amPath()+\"{}\");'.format(file))
    except Exception as e:
        import traceback
        traceback.print_exc(e)
        run_am_src()
        mel.eval('amSrc(amPath()+\"{}\");'.format(file))


def source_autoMonk2():
    source_mel('autoMonk2.mel')


def build_rig(
        root_jnt='c_root_jnt',
        teethHigh=None,
        teethLow=None,
        foot_pivot=0,
        mocap=0,
        global_scale_minus=0,
        deleteTemplateGrps=0,
        rotate_orders_patch=1,
        import_body_picker=1,
        import_facial_picker=1,
        shoulder_twist_patch=1,
        auto_color_controllers=1):

    if teethHigh is None:
        teethHigh = '\"\"'
    if teethLow is None:
        teethLow = '\"\"'

    options = (
        mocap,
        global_scale_minus,
        deleteTemplateGrps,
        rotate_orders_patch,
        import_body_picker,
        import_facial_picker,
        shoulder_twist_patch,
        auto_color_controllers
    )
    LOGGER.debug('options: {}'.format(options))

    options_str = ', '.join([str(_) for _ in options])
    LOGGER.debug('options_str: {}'.format(options_str))

    source_autoMonk2()

    cmd = ('autoMonk2(\"%s\", { %s, %s }, %d, { %s });' % (
        root_jnt, teethHigh, teethLow, foot_pivot, options_str))

    LOGGER.debug('cmd: {}'.format(cmd))
    mel.eval(cmd)


def delete_built_rig():
    source_autoMonk2()
    cmd = ('deleteAutoMonkBuild();')
    LOGGER.debug('cmd: {}'.format(cmd))
    mel.eval(cmd)
