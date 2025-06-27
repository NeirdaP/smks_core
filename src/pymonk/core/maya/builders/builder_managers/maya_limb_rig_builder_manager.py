from typing import List

import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.rigging.actor_config import ActorizeMode
from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builders_registry_setup import (
    get_rig_builders)
from smks_core.src.pymonk.core.maya.builders.enums import Category

from smks_core.src.pymonk.core.exceptions.builders import NotDeletedError
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import (
    RigBuilder)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)


class MayaLimbRigBuilderManager(LimbBuilderManager):
    category = Category.RIG
    function = get_rig_builders

    @classmethod
    def actorize_msh_grp(cls, limb: MayaRootLimb,
                         mode=ActorizeMode.CONSTRAINTS):
        LOGGER.info(f'Actorizing {limb} msh_grp...')

        # for rig_builder in self.rig_builders:
        #     LOGGER.info(f'    rig_builder {rig_builder}...')
        for rig_builder in cls.get_builders(limb):
            if hasattr(rig_builder, 'actorize_msh_grp'):
                rig_builder.actorize_msh_grp(mode=mode)

        limb.progress.run_progress_handlers()

    @classmethod
    def unactorize_msh_grp(cls, limb: MayaRootLimb,
                         mode=ActorizeMode.CONSTRAINTS):
        LOGGER.info(f'Actorizing {limb} msh_grp...')

        # for rig_builder in self.rig_builders:
        #     LOGGER.info(f'    rig_builder {rig_builder}...')
        for rig_builder in cls.get_builders(limb):
            if hasattr(rig_builder, 'actorize_msh_grp'):
                rig_builder.unactorize_msh_grp(mode=mode)

        limb.progress.run_progress_handlers()

    @classmethod
    def get_builders(cls, limb) -> List[RigBuilder]:
        return super().get_builders(limb)

    @staticmethod
    def delete_protected_groups(limb: MayaRootLimb):
        model = limb.model
        pm.lockNode(model, lock=False)  # Unlock the model

        protected_groups = limb.protected_groups
        protected_groups.reverse()
        LOGGER.info(f'Deleting protected_groups: {protected_groups}')
        pm.select(clear=True)
        for group in protected_groups:
            LOGGER.info(f'group: {group}')
            children = pm.listRelatives(group, c=True)
            LOGGER.info(f'children: {children}')
            if children:
                LOGGER.info(f'parenting {children} to world...')
                pm.parent(children, world=True)
            pm.lockNode(group, lock=False)
            LOGGER.info(f'Deleting {group}...')
            pm.delete(group)
            if pm.objExists(group):
                raise NotDeletedError(f' Cannot delete \'{group}\' as it has '
                                      'locked or read-only children.')

        pm.lockNode(model, lock=True)  # Ensure the model is
