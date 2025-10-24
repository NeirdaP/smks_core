import pymel.core as pm
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.utils import create_named_node


CONFIG_NULLS = ['browL_anim_null', 'browL_curve_null', 'browR_anim_null',
                'browR_curve_null', 'extraBack_anim_null',
                'extraBack_curve_null', 'extraFront_anim_null',
                'extraFront_curve_null', 'extraTop_anim_null',
                'extraTop_curve_null', 'eyeballL_anim_null',
                'eyeballL_curve_null', 'eyeballR_anim_null',
                'eyeballR_curve_null', 'eyes_anim_null', 'eyes_curve_null',
                'face_anim_null', 'face_curve_null', 'lowerEyelidL_anim_null',
                'lowerEyelidL_curve_null', 'lowerEyelidR_anim_null',
                'lowerEyelidR_curve_null', 'mouth_anim_null',
                'mouth_curve_null', 'pupilL_anim_null', 'pupilL_curve_null',
                'pupilR_anim_null', 'pupilR_curve_null',
                'upperEyelidL_anim_null', 'upperEyelidL_curve_null',
                'upperEyelidR_anim_null', 'upperEyelidR_curve_null', ]


def select_config_nulls():
    pm.select(CONFIG_NULLS, r=True)
    message = 'Selected {} items'.format(len(pm.ls(sl=True)))
    LOGGER.info(message)
    pm.headsUpMessage(message)


def add_mass_compensation(length_attr, main_attr, compensated_attrs,
                          naming_convention=DEFAULT_NAMING_CONVENTION):

    if type(main_attr) is not pm.Attribute:
        raise TypeError('Expected main_attr of type {}, got {}'.format(
            list, type(main_attr)))
    if type(compensated_attrs) is not list:
        raise TypeError('Expected compensated_attrs of type {}, got {}'.format(
            list, type(compensated_attrs)))
    global_scale_attr = pm.Atribute('superROOT.globalScale')

    glob_scl_mdl = create_named_node('global_scale', 'multDoubleLinear')

    squash_ratio_div_md = create_named_node(
        'squash_ratio_div', 'multiplyDivide')
    squash_ratio_div_md.operation.set(2)

    inv_sq_rt_md = create_named_node('inv_sq_rt', 'multiplyDivide')
    inv_sq_rt_md.operation.set(3)
    inv_sq_rt_md.input2.set(-0.5)

    glob_scl_mdl.input1.set(length_attr.get())
    pm.connectAttr(global_scale_attr, glob_scl_mdl.input2)

    pm.connectAttr(length_attr, squash_ratio_div_md.input1X)
    pm.connectAttr(glob_scl_mdl.output, squash_ratio_div_md.input2X)
