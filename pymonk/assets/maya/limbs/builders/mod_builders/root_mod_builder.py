import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.limbs.builders.mod_builders._base_mod_builder import (
    _BaseModBuilder)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         LimbModelMultiAttributeError, )


class RootModBuilder(_BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
        self._DELETE_ATTRIBUTES.update({Ae.GLOBAL_MOD_GRPS})

    @property
    def global_mod_grps(self):
        return self.get_elements(Ae.GLOBAL_MOD_GRPS)

    def _parent_root_limb(self):
        root_model = self.root.model
        lock = pm.lockNode(root_model, q=True, lock=True)
        if lock:
            pm.lockNode(root_model, lock=False)
        root_model.setParent(self.global_system_grp)
        if lock:
            pm.lockNode(root_model, lock=True)

    def build(self):
        self._check_root_model_parent('b')
        self._init_global_mod_groups()
        # self._parent_root_limb()
        self._check_root_model_parent('c')

    def delete(self):
        """
        Override of the AbstractBuilder.delete() method specific to the
        RootModBuilder.
        """
        for attribute_name in self._DELETE_ATTRIBUTES:
            try:
                if attribute_name == Ae.GLOBAL_MOD_GRPS:
                    global_mod_grps = self.global_mod_grps
                    LOGGER.info(
                        f'Found {len(global_mod_grps)} global_mod_grps...')
                    for grp in global_mod_grps:
                        LOGGER.info(f'Getting grp {grp} children...')
                        children = pm.listRelatives(grp, c=True)
                        LOGGER.info(f'{grp} children: {children}')
                        LOGGER.info(f'Parenting {grp} children to the world')
                        if children:
                            pm.parent(children, world=True)
                            LOGGER.info(f'Re-checking {grp} children afterwards')
                            children = pm.listRelatives(grp, c=True)
                            LOGGER.info(f'{grp} children: {children}')
                        assert not children, f'Expected no children, got: {children}.'
                        pm.delete(grp)

                if pm.objExists('msh_grp') :
                    LOGGER.warning('msh_grp should be deleted.')
                self.delete_limb_elements(attribute_name)
            except (MissingLimbModelAttributeError,
                    LimbModelMultiAttributeError) as e:
                continue
