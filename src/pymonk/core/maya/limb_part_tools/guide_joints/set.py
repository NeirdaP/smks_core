from pymel.core.nodetypes import Joint

from smks_core.src.logging.singletons import LOGGER


def reset_left_handed_joint(joint: Joint):
    LOGGER.info(f'joint: {joint} rotation is: {joint.r.get()}. Resetting it.')
    joint.r.set(0, 0, 0)
    LOGGER.info(f'joint: {joint} scale is: {joint.s.get()}. Resetting it.')
    joint.s.set(1, 1, 1)


def lock_joint_xforms(joint: Joint):
    joint.t.set(lock=True)
    joint.r.set(lock=True)
    joint.s.set(lock=True)
    joint.v.set(lock=True)
