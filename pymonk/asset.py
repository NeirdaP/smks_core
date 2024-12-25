from typing import Tuple

from smks_core.logging import LOGGER, get_
from smks_core.maya.decorators import undoable

from smks_core.pymonk.asset_managers import AssetManagers
from smks_core.pymonk.maya.builders.builder_managers.tools import \
    mirror_limb_part
from smks_core.pymonk.asset_structures.asset_structure import AssetStructure

from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions.limbs.limb import LimbTypeError
from smks_core.pymonk.maya.builders.enums import Category
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.pymonk.maya.limb_build_tools import (build_limb_recursively,
                                                    unbuild_limb_recursively,
                                                    mirror_limb_recursively,
                                                    set_level_of_detail_recursively)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_progress_tools import (
    add_limb_handler)
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.maya.limb_tools import (delete_limb,
                                              get_mirror_limb,
                                              add_recursive_children_limbs)
from smks_core.pymonk.maya.limb_hierarchy_tools import (get_children_limbs,
                                                        get_hierarchy_sum)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb

from smks_core.python.time import measure_elapsed_time


class Asset(AssetManagers):
    def __init__(self, root: MayaRootLimb):
        """
        """
        super().__init__(root)

    def _init_from_model(self):
        super()._init_from_model()
        if not self.root.is_root:
            raise LimbTypeError(f'Expected root limb, got: {self.root}')

    @property
    def name(self):
        return self.root.asset_name

    @name.setter
    @unlock_model
    def name(self, new_name):
        self.root.asset_name.set(lock=False)
        self.root.asset_name.set(new_name, lock=True)

    @property
    def size(self):
        """
        Returns:
            Sum of all limbs in the asset structure (for progress bar mostly).
        """
        return get_hierarchy_sum(self.root)


    def mirror_children_limb(self, limb: Limb, mirror_vector: tuple=None,
                             recursive: bool=None) -> Limb:
        """
        Mirror the children of the given limb along the specified
        mirror_vector, provided a mirror_side can be found for each child.
        Centered limbs are ignored. If recursive is set to True, this
        operation is performed recursively on all children of the limb.
        Args:
            limb: The limb to mirror (self._LIMB_TYPE)
            mirror_vector: A 3D vector with one negative value and two
            positive values. Default is (-1, 1, 1).
            recursive: A boolean indicating whether to mirror children
            recursively. Default is False.
        """
        LOGGER.info('')
        LOGGER.info(f'Mirroring: {limb}...')
        mirror_limb = get_mirror_limb(self.root, limb, mirror_vector)
        LOGGER.info(f'{get_(1)}mirror_limb: {mirror_limb}')

        for child in get_children_limbs(limb):
            mirror_child = get_mirror_limb(self.root, child,
                                           mirror_vector=mirror_vector)
            LOGGER.info(f'{get_(2)}mirror_child: {mirror_child}')

            limb.progress.run_progress_handlers()
            if recursive:
                self.mirror_children_limb(child, mirror_vector=mirror_vector,
                                          recursive=recursive)

    @measure_elapsed_time
    def mirror_all_limbs(self, mirror_vector: Tuple[int, int, int]=(-1, 1, 1)):
        """
        Mirror all asset limbs (except those with auto_mirror turned off).
        Args:
            mirror_vector:
        """
        self.mirror_children_limb(self.root, mirror_vector=mirror_vector,
                                  recursive=True)

    def build_all_guides(self):
        """Build all asset guides."""
        root = self.root
        root.progress.add_handlers(root.progress.handlers)
        build_limb_recursively(root, Category.GUIDE)

    def mirror_all_guides(self,
                          from_side=PymonkEnum.LEFT,
                          mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR,
                          custom_shapes: bool=False):
        """Mirror all asset guides."""
        self.root.progress.add_handlers(self.root.progress.handlers)

        # self.root.mirror_guides(from_side=from_side,
        #                         mirror_vector=mirror_vector,
        #                         custom_shapes=custom_shapes,
        #                         recursive=True)
        # self.root.guide.mirror(from_side=from_side,
        #                         mirror_vector=mirror_vector,
        #                         custom_shapes=custom_shapes,
        #                         recursive=True)

        root = self.root
        root.progress.add_handlers(root.progress.handlers)
        mirror_limb_recursively(root, Category.GUIDE,
                                from_side=from_side,
                                mirror_vector = mirror_vector,
                                custom_shapes=custom_shapes)

        # mirror_limb_part(self.root, category=Category.GUIDE,
        #                  from_side=from_side,
        #                  mirror_vector=mirror_vector,
        #                  custom_shapes=custom_shapes, recursive=True)

    def delete_all_guides(self):
        """Delete all asset guides."""
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.delete_guides(recursive=True)
        # self.root.guide.delete(recursive=True)
        unbuild_limb_recursively(self.root, Category.GUIDE)

    def build_all_mod(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.build_mod(recursive=True)
        # self.root.mod.build(recursive=True)
        build_limb_recursively(self.root, Category.MOD)

    def delete_all_mod(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.delete_mod(recursive=True)
        # self.root.mod.delete(recursive=True)
        unbuild_limb_recursively(self.root, Category.MOD)

    def set_limbs_mode(self):
        """Set limb mode"""
        LOGGER.info(f'Setting limbs mode for {self}')
        self.root.set_limbs_mode()

    def set_guides_mode(self):
        LOGGER.info(f'Setting guides mode for {self}')
        self.root.set_guides_mode()

    def set_animation_mode(self):
        LOGGER.info(f'Setting animation mode for {self}')
        self.root.set_animation_mode()

    def build_all_rig(self, actorize_msh_grp=False):
        LOGGER.info(f'build_all_rig...')
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.rig.build(recursive=True)
        # self.root.post_rig.build(recursive=True)
        build_limb_recursively(self.root, Category.RIG)
        if actorize_msh_grp:
            self._actorize_msh_grp()
        build_limb_recursively(self.root, Category.POST_RIG)

    @measure_elapsed_time
    def delete_all_rig(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.rig.delete(recursive=True)
        unbuild_limb_recursively(self.root, Category.RIG)

    def delete_all_limbs(self, memory_locs=True, protected_groups=False):
        root = self.root

        root.progress.add_handlers(root.progress.handlers)
        unbuild_limb_recursively(root, Category.RIG)
        unbuild_limb_recursively(root, Category.MOD)
        unbuild_limb_recursively(root, Category.GUIDE)

        # self.root.rig.delete(recursive=True)
        # self.root.mod.delete(recursive=True)
        # self.root.guide.delete(memory_locs=memory_locs, recursive=True)

        # self.root.delete(protected_groups=protected_groups, recursive=True)
        delete_limb(self.root, recursive=True)

        if protected_groups:
            self._delete_protected_groups()

    def add_msh_grp_content(self, transforms):
        import pymel.core as pm
        msh_grp = self.root.msh_grp
        transforms_set = set(transforms)
        if msh_grp in transforms_set:
            transforms_set.remove(msh_grp)
        assert msh_grp, f'Expected a msh_grp, got: {msh_grp}.'
        assert msh_grp not in transforms_set, (
            f'Cannot have msh_grp {msh_grp} in the transforms to parent.')
        if transforms_set:
            pm.select(cl=True)
            pm.parent(transforms, msh_grp)

    def set_asset_level_of_detail(self, level):
        set_level_of_detail_recursively(self.root, level)

    @undoable
    def apply_preset(self, asset_structure: AssetStructure):
        """
        Apply an asset preset on self.root_limb_model
        Args:
            asset_structure: asset structure instance

        Raises:
            ExistingAssetStructureError: if limb has children.
        """
        root_model_name = f'{self.root.model}'
        limb = self.root
        hierarchy_dict = asset_structure.root_dict
        add_recursive_children_limbs(root_model_name, limb, hierarchy_dict)

    def add_handler(self, handler: object):
        # self.root.progress.add_handler(handler)
        add_limb_handler(self.root, handler, recursive=True)
