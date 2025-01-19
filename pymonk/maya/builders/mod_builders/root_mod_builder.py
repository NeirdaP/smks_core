import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pymonk.maya.builders.mod_builders.mod_builder import (
    ModMayaBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError, LimbModelMultiAttributeError)
from smks_core.pymonk.maya.root_limb_attributes import RootLimbAttribute


class RootModBuilder(ModMayaBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(RootLimbAttribute.GLOBAL_MOD_GRPS)

    def _parent_root_limb(self):
        root_model = self.root.model
        lock = pm.lockNode(root_model, q=True, lock=True)
        if lock:
            pm.lockNode(root_model, lock=False)
        root_model.setParent(self.root.system_grp)
        if lock:
            pm.lockNode(root_model, lock=True)

    def build(self):
        self._check_root_model_parent('b')
        self._init_root_system_grp()
        self._init_global_msh_grp()
        # self._parent_root_limb()
        self._check_root_model_parent('c')

    def delete(self):
        """
        Override of the AbstractBuilder.delete() method specific to the
        RootModBuilder.
        """
        for attribute_name in self.allowed_elements:
            try:
                if attribute_name == RootLimbAttribute.GLOBAL_MOD_GRPS:
                    global_mod_grps = self.root.global_mod_grps
                    LOGGER.info(
                        f'Found {len(global_mod_grps)} global_mod_grps...')
                    for grp in global_mod_grps:
                        LOGGER.info(f'Getting grp {grp} children...')
                        children = pm.listRelatives(grp, c=True)
                        LOGGER.info(f'{grp} children: {children}')
                        LOGGER.info(f'Parenting {grp} children to the world')
                        if children:
                            pm.parent(children, world=True)
                            LOGGER.info(f'Re-checking {grp} children '
                                        f'afterwards')
                            children = pm.listRelatives(grp, c=True)
                            LOGGER.info(f'{grp} children: {children}')
                        assert not children, (f'Expected no children, got: '
                                              f'{children}.')
                        pm.delete(grp)

                if pm.objExists('msh_grp') :
                    LOGGER.warning('msh_grp should be deleted.')
                self.limb.elements.delete(attribute_name)
            except (MissingLimbModelAttributeError,
                    LimbModelMultiAttributeError) as e:
                continue
