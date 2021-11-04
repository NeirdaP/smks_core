import pymel.core as pm
from smks_core.utils.python import logging_tools
from smks_core.rigging import naming, rig_tools

CONFIG_NULLS = [
    u'browL_anim_null',
    u'browL_curve_null',
    u'browR_anim_null',
    u'browR_curve_null',
    u'extraBack_anim_null',
    u'extraBack_curve_null',
    u'extraFront_anim_null',
    u'extraFront_curve_null',
    u'extraTop_anim_null',
    u'extraTop_curve_null',
    u'eyeballL_anim_null',
    u'eyeballL_curve_null',
    u'eyeballR_anim_null',
    u'eyeballR_curve_null',
    u'eyes_anim_null',
    u'eyes_curve_null',
    u'face_anim_null',
    u'face_curve_null',
    u'lowerEyelidL_anim_null',
    u'lowerEyelidL_curve_null',
    u'lowerEyelidR_anim_null',
    u'lowerEyelidR_curve_null',
    u'mouth_anim_null',
    u'mouth_curve_null',
    u'pupilL_anim_null',
    u'pupilL_curve_null',
    u'pupilR_anim_null',
    u'pupilR_curve_null',
    u'upperEyelidL_anim_null',
    u'upperEyelidL_curve_null',
    u'upperEyelidR_anim_null',
    u'upperEyelidR_curve_null',
]


def select_config_nulls():
    pm.select(CONFIG_NULLS, r=True)
    message = 'Selected {} items'.format(len(pm.ls(sl=True)))
    LOGGER.info(message)
    pm.headsUpMessage(message)


def add_mass_compensation(
        length_attr, main_attr, compensated_attrs,
        naming_convention=naming.DEFAULT_NAMING_CONVENTION):

    if type(main_attr) is not pm.Attribute:
        raise TypeError('Expected main_attr of type {}, got {}'.format(
            list, type(main_attr)))
    if type(compensated_attrs) is not list:
        raise TypeError('Expected compensated_attrs of type {}, got {}'.format(
            list, type(compensated_attrs)))
    global_scale_attr = pm.Atribute('superROOT.globalScale')

    glob_scl_mdl = rig_tools.create_node('global_scale', 'multDoubleLinear')

    squash_ratio_div_md = rig_tools.create_node(
        'squash_ratio_div', 'multiplyDivide')
    squash_ratio_div_md.operation.set(2)

    inv_sq_rt_md = rig_tools.create_node('inv_sq_rt', 'multiplyDivide')
    inv_sq_rt_md.operation.set(3)
    inv_sq_rt_md.input2.set(-0.5)

    glob_scl_mdl.input1.set(length_attr.get())
    pm.connectAttr(global_scale_attr, glob_scl_mdl.input2)

    pm.connectAttr(length_attr, squash_ratio_div_md.input1X)
    pm.connectAttr(glob_scl_mdl.output, squash_ratio_div_md.input2X)
