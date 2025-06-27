from maya import cmds

from smks_core.src.exceptions import RigModeError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.actor_config import ActorizeMode
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder


class CogSkinRigBuilder(SkinRigBuilder):
    def actorize_msh_grp(self, mode: ActorizeMode = ActorizeMode.CONSTRAINTS):
        last_actor_controller = str(self.fk_anims[-1])
        msh_grp = str(self.root_msh_grp)
        if mode is ActorizeMode.CONSTRAINTS:
            LOGGER.info('Actorizing msh grp with constraints...')
            args = (last_actor_controller, msh_grp)
            cmds.parentConstraint(*args, maintainOffset=True)
            cmds.scaleConstraint(*args, maintainOffset=True)
        elif mode is ActorizeMode.MATRIX:
            LOGGER.info('Actorizing msh grp with matrix connections...')
            raise NotImplementedError('Please implement first')
            # _matrix_constraint(last_actor_controller, [msh_grp,], mo=True)
        else:
            raise RigModeError(f'Unrecognized ActorizeMode: {mode}.')
