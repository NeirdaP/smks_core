from maya import cmds, mel

from smks_core.logging import LOGGER


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    cmds.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(cmds.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')
