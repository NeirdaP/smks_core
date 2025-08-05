from pathlib import Path

from maya import cmds

from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.rigging.actor_config import ActorizeMode
from smks_core.src.pipe.directories import get_asset_data_directory

from smks_core.src.pymonk.core.assets.asset_managers import AssetManagers
from smks_core.src.pymonk.core.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.src.pymonk.core.decorators import add_progress_handlers

from smks_core.src.pymonk.core.limbs.limb import Limb

from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.maya.maths.constants import MIRROR_VECTOR

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.xforms import(
    get_guide_names_for_placement_recursive, get_guide_joints_recursive)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_build_tools import (
    build_limb_recursively, unbuild_limb_recursively, mirror_limb_recursively,
    delete_limb_and_children)

from smks_core.src.pymonk.core.maya.limb_tools import (
    get_or_create_mirror_limb, add_recursive_children_limbs)
from smks_core.src.pymonk.core.maya.maya_limb_managers.\
    maya_limb_progress_tools import add_limb_handler
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_hierarchy_sum)
from smks_core.src.python.maths.vectors.data_formats import Vector3

from smks_core.src.python.time import measure_elapsed_time


class Asset(AssetManagers):
    @property
    def name(self):
        return self.root.asset_name

    @name.setter
    def name(self, new_name):
        self.root.asset_name = new_name

    @property
    def data_directory(self):
        if self.root.data_directory is None:
            self.root.data_directory = get_asset_data_directory()
        return self.root.data_directory

    @data_directory.setter
    def data_directory(self, data_directory):
        self.root.data_directory = data_directory

    @property
    def task_name(self):
        return self.root.task_name

    @task_name.setter
    def task_name(self, task_name):
        self.root.task_name = task_name

    @property
    def size(self):
        """
        Returns:
            Sum of all limbs in the asset structure (for progress bar mostly).
        """
        return get_hierarchy_sum(self.root)

    def mirror_children_limb(self, limb: Limb,
                             mirror_vector: Vector3=MIRROR_VECTOR,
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
        mirror_limb = get_or_create_mirror_limb(self.root, limb, mirror_vector)
        LOGGER.info(f'{get_(1)}mirror_limb: {mirror_limb}')

        for child in get_children_limbs(limb):
            mirror_child = get_or_create_mirror_limb(
                    self.root, child, mirror_vector=mirror_vector)
            LOGGER.info(f'{get_(2)}mirror_child: {mirror_child}')

            if recursive:
                self.mirror_children_limb(child, mirror_vector=mirror_vector,
                                          recursive=recursive)
        limb.progress.run_progress_handlers()

    @measure_elapsed_time
    def mirror_all_limbs(self, mirror_vector: Vector3=MIRROR_VECTOR):
        """
        Mirror all asset limbs (except those with auto_mirror turned off).
        Args:
            mirror_vector:
        """
        self.mirror_children_limb(self.root, mirror_vector=mirror_vector,
                                  recursive=True)

    @add_progress_handlers
    def build_all_guides(self):
        """Build all asset guides."""
        for category in (Category.GUIDE, Category.POST_GUIDE):
            build_limb_recursively(self.root, category)

    @add_progress_handlers
    def mirror_all_guides(self,
                          from_side=SideName.LEFT,
                          mirror_vector: Vector3=MIRROR_VECTOR,
                          custom_shapes: bool=False):
        """Mirror all asset guides."""
        mirror_limb_recursively(self.root, Category.GUIDE,
                                from_side=from_side,
                                mirror_vector = mirror_vector,
                                custom_shapes=custom_shapes)

    @add_progress_handlers
    def delete_all_guides(self):
        """Delete all asset guides."""
        unbuild_limb_recursively(self.root, Category.GUIDE)

    @add_progress_handlers
    def build_all_mod(self):
        build_limb_recursively(self.root, Category.MOD)

    @undoable
    @add_progress_handlers
    def delete_all_mod(self):
        unbuild_limb_recursively(self.root, Category.MOD)

    def set_limbs_mode(self):
        """Set limb mode"""
        LOGGER.info(f'Setting limbs mode for {self}')
        self.root.set_limbs_mode()

    def set_guides_mode(self):
        """Show Guides and Hide limbs, system and anim groups."""
        LOGGER.info(f'Setting guides mode for {self}')
        self.root.set_guides_mode()

    def set_animation_mode(self):
        """Show Animation Controllers and Hide limbs, system and guides."""
        LOGGER.info(f'Setting animation mode for {self}')
        self.root.set_animation_mode()

    @add_progress_handlers
    def build_all_rig(self, actorize_msh_grp=False,
                      mode=ActorizeMode.CONSTRAINTS):
        LOGGER.info(f'build_all_rig...')
        LOGGER.info(f'actorize_msh_grp: {actorize_msh_grp}')
        build_limb_recursively(self.root, Category.RIG)
        if actorize_msh_grp:
            self._actorize_msh_grp(mode=mode)
        build_limb_recursively(self.root, Category.POST_RIG)

    @add_progress_handlers
    def unactorize_msh_grp(self):
        LOGGER.info(f'build_all_rig...')
        self._unactorize_msh_grp()

    @add_progress_handlers
    @measure_elapsed_time
    def delete_all_rig(self):
        unbuild_limb_recursively(self.root, Category.RIG)

    def delete_all_limbs(self, memory_locs=True, protected_groups=False):
        delete_limb_and_children(self.root)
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

    def store_asset_data_directory(self, asset_data_directory: Path):
        attr_name = 'asset_data_directory'
        model_name = str(self.root.model)
        asset_data_directory_attr_name = f'{model_name}.{attr_name}'
        if not cmds.objExists(asset_data_directory_attr_name):
            asset_data_directory_attr = add_model_attribute(
                    model_name, StringAttr(attr_name))
            LOGGER.info(f'Added new attribute: '
                        f'{asset_data_directory_attr_name}')
        cmds.setAttr(asset_data_directory_attr_name,
                     str(asset_data_directory), type='string')

    def set_asset_level_of_detail(self, level):
        # set_level_of_detail_recursively(self.root, level)  # Deprecated
        cmds.setAttr(str(self.root.level_of_detail_attr), level)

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

    def get_guides(self):
        return get_guide_names_for_placement_recursive(self.root)

    def get_guide_joints(self):
        return get_guide_joints_recursive(self.root)

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({self.name})'
