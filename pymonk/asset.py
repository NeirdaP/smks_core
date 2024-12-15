from typing import Tuple

from smks_core.logging import LOGGER, get_
from smks_core.maya.decorators import undoable

from smks_core.pymonk.asset_managers import AssetManagers
from smks_core.pymonk.maya.builders.builder_tools import mirror_limb_part
from smks_core.pymonk.maya.builders.enums import PartBuilder
from smks_core.pymonk.asset_structures.asset_structure import AssetStructure

from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import LimbTypeError
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_progress_tools import (
    add_limb_handler)
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.maya.limb_tools import (get_children_limbs, delete_limb,
                                              get_mirror_limb)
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
        return self.recursive_get_sum()

    def recursive_get_sum(self) -> int:
        """
        Recursive function that loops onto itself to ask every limb and all
        of their children to return the sum of all nested children.
        """
        LOGGER.info(f'self: {self}')
        children = get_children_limbs(self.root)
        LOGGER.info(f'children: {children}')
        sum_children = 0
        if children:
            # Change the recursive calls to get the sum of all children
            sum_children = sum(len(child.get_models_children())
                               for child in children)
            assert isinstance(sum_children, int)
            LOGGER.info(f'sum_children: {sum_children}')
        return sum_children + 1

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
        self.root.progress.add_handlers(self.root.progress.handlers)
        self.build_limb(self.root, PartBuilder.GUIDE, recursive=True)


    def mirror_all_guides(self, from_side=PymonkEnum.LEFT,
                          mirror_vector=(-1, 1, 1), custom_shapes=False):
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
        mirror_limb_part(self.root, PartBuilder.GUIDE, from_side=from_side,
                         mirror_vector=mirror_vector,
                         custom_shapes=custom_shapes, recursive=True)

    def delete_all_guides(self):
        """Delete all asset guides."""
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.delete_guides(recursive=True)
        self.root.guide.delete(recursive=True)

    def build_all_mod(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.build_mod(recursive=True)
        # self.root.mod.build(recursive=True)
        self.build_limb(self.root, PartBuilder.MOD, recursive=True)

    def delete_all_mod(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.delete_mod(recursive=True)
        self.root.mod.delete(recursive=True)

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
        self.build_limb(self.root, PartBuilder.RIG, recursive=True)
        if actorize_msh_grp:
            self._actorize_msh_grp()
        self.build_limb(self.root, PartBuilder.POST_RIG, recursive=True)

    @measure_elapsed_time
    def delete_all_rig(self):
        self.root.progress.add_handlers(self.root.progress.handlers)
        # self.root.rig.delete(recursive=True)
        self.unbuild_limb(self.root, PartBuilder.RIG, recursive=True)

    def delete_all_limbs(self, memory_locs=True, protected_groups=False):
        self.root.progress.add_handlers(self.root.progress.handlers)

        self.unbuild_limb(self.root, PartBuilder.RIG, recursive=True)

        self.unbuild_limb(self.root, PartBuilder.MOD, recursive=True)
        self.unbuild_limb(self.root, PartBuilder.GUIDE, recursive=True)

        # self.root.rig.delete(recursive=True)
        # self.root.mod.delete(recursive=True)
        # self.root.guide.delete(memory_locs=memory_locs, recursive=True)

        # self.root.delete(protected_groups=protected_groups, recursive=True)
        delete_limb(self.root, recursive=True,
                    protected_groups=protected_groups)

        if protected_groups:
            self._delete_protected_groups()

    def add_msh_grp_content(self, transforms):
        import pymel.core as pm
        msh_grp = self.root.msh_grp
        LOGGER.info(f'parenting: {transforms} to msh_grp {msh_grp}...')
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
        self.root.set_level_of_detail(level, recursive=True)

    @undoable
    def apply_preset(self, asset_structure: AssetStructure):
        """
        Apply an asset preset on self.root_limb_model
        Args:
            asset_structure: asset structure instance

        Raises:
            ExistingAssetStructureError: if limb has children.
        """
        root_dict = asset_structure.root_dict
        self.structure.add_recursive_children_limbs(self.root, root_dict)

    def add_handler(self, handler: object):
        # self.root.progress.add_handler(handler)
        add_limb_handler(self.root, handler, recursive=True)
