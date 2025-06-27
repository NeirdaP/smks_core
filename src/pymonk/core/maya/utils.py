from maya import cmds

from smks_core.src.logging.singletons import LOGGER


def set_maya_to_limbs_mode():
    """
    Disable Maya selection of all rigging except for nurbsSurface
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(joint=True)


def set_maya_to_guides_mode():
    """
    Disable Maya selection of all rigging except for nurbsSurface
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(nurbsSurface=True)


def set_maya_to_animation_mode():
    """
    Disable Maya selection of all rigging except for nurbsCurves
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(nurbsCurve=True)


def hide(*args, **kwargs):
    LOGGER.info(f'args: {args}')
    LOGGER.info(f'kwargs: {kwargs}')
    LOGGER.info(f'Hiding {args} {kwargs}...')
    cmds.hide(*args, **kwargs)


def show_hidden(*args, **kwargs):
    LOGGER.info(f'args: {args}')
    LOGGER.info(f'kwargs: {kwargs}')
    LOGGER.info(f'Showing {args} {kwargs}...')
    cmds.showHidden(*args, **kwargs)
