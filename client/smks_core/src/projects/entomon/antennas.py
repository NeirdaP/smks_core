import maya.cmds
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


def smart_rig():

    for side in ('L', 'R'):
        maya.cmds.select(cl=True)
        antenna_name = '{}_antenna'.format(side)

        logger = LOGGER.getLogger('maya_tools')

        # Get Antenna controllers
        antenna_controllers = maya.cmds.ls(
            '{}_horn??_anim'.format(side), sn=True)
        logger.debug('antenna_controllers:')
        for i, controller in enumerate(antenna_controllers):
            logger.debug('{}- {}'.format(SPACE, controller))

        new_joints = []
        settings = (
            (antenna_controllers[0], 'start'),
            (antenna_controllers[-1], 'end'),
        )
        for controller, name in settings:
            # Get Matrices from controllers
            matrix = maya.cmds.xform(controller, q=True, ws=True, matrix=True)

            # Create new controller
            # controller_name = '{}_{}_anim'.format(antenna_name, name)
            # new_controller = maya.cmds.circle(
            #     normal=(1, 0, 0), n=controller_name)[0]
            # new_controllers.append(new_controller)

            joint_name = '{}_{}_jnt'.format(antenna_name, name)
            new_joint = maya.cmds.joint(n=joint_name)

            # Set Matrix on new controller
            maya.cmds.xform(new_joint, ws=True, matrix=matrix)
            new_joints.append(new_joint)
