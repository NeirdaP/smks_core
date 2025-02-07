from typing import TypeVar, Tuple

from smks_core.logging import LOGGER, SPACE
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)

from smks_core.maya.rigging.actor_config import ActorizeModes
from smks_core.pymonk.assets.asset_structures.asset_structure import (
    AssetStructure)
from smks_core.pymonk.assets.maya._maya_asset_animation_manager import (
    _MayaAssetAnimationManager)

from smks_core.maya.nodes.xforms.pymel import get_mirror_position
from smks_core.maya.naming_conventions.sides import get_mirror_side_name
from smks_core.pymonk.assets.maya._maya_asset_structure_manager import (
    _MayaAssetStructureManager)
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.assets.maya.limbs.settings.tools import (
    get_limb_settings, get_root_limb_settings_from_name)

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         NoMirrorLimbError,
                                         ExistingAssetStructureError, )
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_decorators import (
    unlock_model)

from smks_core.python.time import measure_elapsed_time


# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='MayaAsset')


class MayaAsset(_MayaAssetAnimationManager):

    @classmethod
    def _check_mirrored_vector(cls, child_limb, mirror_child_limb, attribute):
        """
        Check if a mirrored vector matches the expected mirror image.

        Args:
            child_limb (Limb): The original limb or object.
            mirror_child_limb (Limb): The mirrored limb or object to compare
            with.
            attribute (str): The name of the attribute representing the vector.

        Raises:
            ValueError: If the mirrored vector doesn't match the expected
            mirror image.

        The method compares the vector of the 'child_limb' with the expected
        mirrored vector
        and raises a ValueError if they are not equal.

        Example:
        If 'child_limb.get_attribute_value(attribute)' returns (1, 2, 3), then
        'mirror_child_limb.get_attribute_value(attribute)' should return
        (-1, -2, -3).
        If not, a ValueError is raised with a descriptive error message.

        Args:
            child_limb (Limb): The original limb or object.
            mirror_child_limb (Limb): The mirrored limb or object to compare
            with.
            attribute (str): The name of the attribute representing the vector.

        Raises:
            ValueError: If the mirrored vector doesn't match the expected
            mirror image.

        """
        source_vector = child_limb.get_attribute_value(attribute)
        mirror_vector = mirror_child_limb.get_attribute_value(attribute)
        expected_vector = tuple([-1 * _ for _ in source_vector])
        if mirror_vector != expected_vector:
            raise ValueError(f'Expected mirror {attribute} {expected_vector} '
                             f'from {source_vector}, got {mirror_vector}.')

    @classmethod
    def _check_mirrored_aim_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb,
                                   Ae.AIM_VECTOR)

    @classmethod
    def _check_mirrored_up_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb, Ae.UP_VECTOR)

    def __init__(self, *args, **kwargs):
        """

        Args:
            name: optional Name when creating a new asset
            *args:
            **kwargs:
        """
        super().__init__(*args, **kwargs)
        self._LIMB_TYPE = ExtendedMayaLimb

    def _init_from_model(self):
        super()._init_from_model()
        assert self.type == PymonkEnum.ROOT

    @property
    def name(self):
        LOGGER.info('Returning asset_name...')
        asset_name = self.model.asset_name.get()
        LOGGER.info(f'asset_name: {asset_name}')
        return self.get_attribute_value(Ae.ASSET_NAME)

    @name.setter
    @unlock_model
    def name(self, new_name):
        self.model.asset_name.set(lock=False)
        self.model.asset_name.set(new_name, lock=True)

    @property
    def parent(self):
        return None

    @property
    def size(self):
        """
        Returns:
            Sum of all limbs in the asset structure (for progress bar mostly).
        """
        return self.recursive_get_sum()

    @property
    def background_path(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_PATH)
        except MissingLimbModelAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = Ae.BACKGROUND_PATH
        try:
            attr = self.get_attribute(bg_attr_model)
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            attr = self.get_attribute(bg_attr_model)
        attr.set(path)

    @property
    def background_pos(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = Ae.BACKGROUND_POS
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = Ae.BACKGROUND_SCALE
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

    def add_mirror_limb(self, original_limb: MAYA_LIMB, mirror_side: str,
                        original_parent: MAYA_LIMB, mirror_vector=(-1, 1, 1)):
        """
        Identify a mirror parent from given original_limb and add a new mirror
        child to it with same settings as original_limb, but a mirrored side
        and position.
        Args:
            original_limb:
            mirror_side: mirror side name (str)
            original_parent:
            mirror_vector: mirror vector to compute mirror position (tuple,
            list)

        Returns:

        """
        mirror_parent = original_parent.get_mirror_parent()
        mirror_position = get_mirror_position(item=original_limb.model,
                                              parent=mirror_parent.model,
                                              mirror_vector=mirror_vector)
        # child_limb_settings = self.get_limb_settings(original_limb.type)
        child_limb_settings = original_limb.limb_settings
        LOGGER.info(f'child_limb_settings.segments 1:'
                    f' {child_limb_settings.segments}')
        original_limb.update_from_current_settings(child_limb_settings)
        LOGGER.info(f'child_limb_settings.segments 2:'
                    f' {child_limb_settings.segments}')

        global_index = self.structure.get_next_global_index()
        child_limb_settings.global_index = global_index
        child_limb_settings.set_side(mirror_side)
        new_mirror_child = self.structure.add_child_limb(
                mirror_parent, child_limb_settings, position=mirror_position)

        mirror_child = original_limb.get_mirror_limb()

        if mirror_child.model != new_mirror_child.model:
            raise RuntimeError(f'Expected mirror_child: {new_mirror_child}, '
                               f'got: {mirror_child}.')
        return mirror_child

    def mirror(self, limb: MAYA_LIMB, mirror_vector: tuple=(-1, 1, 1),
               recursive: bool=False):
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
        for child in limb.children:
            side = child.side
            if side in PymonkEnum.MIRROR_SIDES:
                mirror_side = get_mirror_side_name(side)
                if mirror_side:
                    try:
                        mirror_child = child.get_mirror_limb()
                    except NoMirrorLimbError:
                        mirror_child = self.add_mirror_limb(
                            original_limb=child, mirror_side=mirror_side,
                            original_parent=limb, mirror_vector=mirror_vector)
                    mirror_child.symmetries(child)
                    self._check_mirrored_aim_vector(child, mirror_child)
                    self._check_mirrored_up_vector(child, mirror_child)
            self.run_progress_handlers()

            if recursive:
                self.mirror(child, mirror_vector=mirror_vector,
                            recursive=recursive)

    @measure_elapsed_time
    def mirror_all_limbs(self, mirror_vector: Tuple[int, int, int]=(-1, 1, 1)):
        """
        Mirror all asset limbs (except those with auto_mirror turned off).
        Args:
            mirror_vector:
        """
        self.mirror(self.root, mirror_vector=mirror_vector, recursive=True)

    @measure_elapsed_time
    def mirror_all_limbs(self,
                         mirror_vector: Tuple[int, int, int] = (-1, 1, 1)):
        """
        Mirror all asset limbs (except those with auto_mirror turned off).

        Args:
            mirror_vector: A tuple of three integers indicating the mirror
            axis.
        """
        self.mirror(self.root, mirror_vector=mirror_vector, recursive=True)

    def build_all_guides(self):
        """Build all asset guides."""
        self.root.add_handlers(self.handlers)
        self.root.build_guides(recursive=True)

    def mirror_all_guides(self, from_side=PymonkEnum.LEFT,
                          mirror_vector=(-1, 1, 1), custom_shapes=False):
        """Mirror all asset guides."""
        self.root.add_handlers(self.handlers)
        self.root.mirror_guides(from_side=from_side,
                                mirror_vector=mirror_vector,
                                custom_shapes=custom_shapes,
                                recursive=True)

    def delete_all_guides(self):
        """Delete all asset guides."""
        self.root.add_handlers(self.handlers)
        self.root.delete_guides(recursive=True)

    def build_all_mod(self):
        self.root.add_handlers(self.handlers)
        self.root.build_mod(recursive=True)

    def delete_all_mod(self):
        self.root.add_handlers(self.handlers)
        self.root.delete_mod(recursive=True)

    def set_limbs_mode(self):
        """Set limb mode"""
        LOGGER.info(f'Setting limbs mode for {self}')
        for builder in self.guide_builders:
            builder.set_limbs_mode()

    def set_guides_mode(self):
        LOGGER.info(f'Setting guides mode for {self}')
        for builder in self.guide_builders:
            builder.set_guides_mode()

    def set_animation_mode(self):
        LOGGER.info(f'Setting animation mode for {self}')
        for builder in self.rig_builders:
            builder.set_animation_mode()

    def build_all_rig(self, actorize_msh_grp=False):
        LOGGER.info(f'build_all_rig...')
        self.root.add_handlers(self.handlers)
        self.root.build_rig(recursive=True)
        self.root.build_post_rig(recursive=True)
        if actorize_msh_grp:
            self.root.actorize_msh_grp(mode=ActorizeModes.CONSTRAINTS)

    @measure_elapsed_time
    def delete_all_rig(self):
        self.root.add_handlers(self.handlers)
        self.root.delete_rig(recursive=True)

    def delete_all_limbs(self, memory_locs=True, protected_groups=False):
        self.root.add_handlers(self.handlers)
        self.root.delete_rig(recursive=True)
        self.root.delete_mod(recursive=True)
        self.root.delete_guides(memory_locs=memory_locs, recursive=True)
        self.root.delete(protected_groups=protected_groups, recursive=True)

    def delete_limbs(self, limbs):
        """
        Sort the limb through their global index and then reverts the order
        to get a deletable list where children are deleted before their
        parent to minimize the risks of raising an exception.
        Args:
            limbs:

        Returns:

        """
        sorted_limbs = self.sort_limbs(limbs)
        sorted_limbs.reverse()
        deleted_limbs = []
        for limb in sorted_limbs:
            limb_name = limb.sided_unique_label
            limb.delete()
            LOGGER.info(f'{SPACE}Deleted {limb_name}.')
            deleted_limbs.append(limb_name)
        LOGGER.info(f'Deleted {len(deleted_limbs)} limbs.')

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

    def apply_preset(self, asset_structure: AssetStructure):
        """
        Apply an asset preset on self.root_limb_model
        Args:
            asset_structure: asset structure instance

        Raises:
            ExistingAssetStructureError: if limb has children.
        """
        if self.children:
            raise ExistingAssetStructureError(
                    f'Asset structures can only be applied to a single root '
                    f'limb. Current asset {self.name} already has '
                    f'{self.size} limbs. Please delete them all before '
                    f'applying asset structure to a new root limb.')

        root_dict = asset_structure.root_dict
        self.structure.add_recursive_children_limbs(root_dict,
                                                    self)
