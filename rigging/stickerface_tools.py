import pymel.core as pm
import logging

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
    logging.info(message)
    pm.headsUpMessage(message)
