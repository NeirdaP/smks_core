from pathlib import Path
from typing import List, Tuple, Optional, Union

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, ObjectSet

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.set.pymel import (hide_items,
                                                           show_items)
from smks_core.src.pymonk.core.exceptions.limbs.limb import LimbTypeError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.builders.limb_initializers.\
    root_limb_initializer import RootLimbInitializer
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes\
    import RootLimbAttribute
from smks_core.src.maya.nodes.naming.utils import (
    get_short_name, remove_namespaces_from_maya_name)
from smks_core.src.pymonk.core.maya.utils import validate_asset_root_directory


class MayaRootLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)
        maya_limb_model_name = str(maya_limb_model)
        maya_limb_model_short_name = get_short_name(maya_limb_model_name)
        maya_limb_model_short_name = remove_namespaces_from_maya_name(
                maya_limb_model_short_name)
        if not maya_limb_model_short_name == 'root_limb':
            raise LimbTypeError(f'Expected root, got: {maya_limb_model}')

    # region Properties
    @property
    def asset_name_attr(self):
        return self.attribute.get(RootLimbAttribute.ASSET_NAME)

    @property
    def asset_name(self) -> str:
        return self.attribute.get_value(RootLimbAttribute.ASSET_NAME)

    @asset_name.setter
    def asset_name(self, new_name):
        self.attribute.set(RootLimbAttribute.ASSET_NAME, new_name)

    @property
    def data_directory(self) -> Optional[Path]:
        try:
            path = self.attribute.get_value(RootLimbAttribute.DATA_DIRECTORY)
            if not path:
                return None
            else:
                validate_asset_root_directory(path)
                return Path(path)

        except MissingLimbModelAttributeError:
            return None

    @data_directory.setter
    def data_directory(self, data_directory: Path):
        data_dir_attr = RootLimbAttribute.DATA_DIRECTORY
        try:
            validate_asset_root_directory(data_directory)
            self.attribute.set(data_dir_attr, data_directory)
        except MissingLimbModelAttributeError as e:
            LOGGER.info(f'{e}. Adding it...')
            attr = self.attribute.add(data_dir_attr)
            self.attribute.set(data_dir_attr, data_directory)

    @property
    def task_name(self) -> Optional[str]:
        try:
            return self.attribute.get_value(RootLimbAttribute.TASK_NAME)
        except MissingLimbModelAttributeError:
            return None

    @task_name.setter
    def task_name(self, task_name):
        data_dir_attr = RootLimbAttribute.TASK_NAME
        try:
            self.attribute.set(data_dir_attr, task_name)
        except MissingLimbModelAttributeError as e:
            LOGGER.info(f'{e}. Adding it...')
            attr = self.attribute.add(data_dir_attr)
            self.attribute.set(data_dir_attr, task_name)

    @property
    def background_path(self):
        try:
            return self.attribute.get_value(RootLimbAttribute.BACKGROUND_PATH)
        except MissingLimbModelAttributeError:
            return None

    @background_path.setter
    def background_path(self, path: Path):
        bg_path_attr = RootLimbAttribute.BACKGROUND_PATH
        try:
            self.attribute.set(bg_path_attr, path)
        except MissingLimbModelAttributeError as e:
            LOGGER.info(f'{e}. Adding it...')
            attr = self.attribute.add(bg_path_attr)
            self.attribute.set(bg_path_attr, path)

    @property
    def background_pos(self) -> Optional[Tuple[int, int]]:
        try:
            return self.attribute.get_value(RootLimbAttribute.BACKGROUND_POS)
        except MissingLimbModelAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, coordinates: Union[list, tuple]):
        bg_pos_attr = RootLimbAttribute.BACKGROUND_POS
        try:
            attr = self.attribute.get(bg_pos_attr)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            LOGGER.info(f'Adding attribute: {bg_pos_attr} ...')
            attr = self.attribute.add(bg_pos_attr)
            LOGGER.info(f'bg_pos_attr: {attr}')
        attr.set(coordinates)

    @property
    def background_scale(self) -> Optional[float]:
        try:
            return self.attribute.get_value(RootLimbAttribute.BACKGROUND_SCALE)
        except MissingLimbModelAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, scale: float):
        bg_scale_attr = RootLimbAttribute.BACKGROUND_SCALE
        try:
            attr = self.attribute.get(bg_scale_attr)
            LOGGER.info(f'attr1: {attr}')
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            LOGGER.info(f'Adding attribute: {bg_scale_attr} ...')
            attr = self.attribute.add(bg_scale_attr)
            LOGGER.info(f'bg_scale_attr: {attr}')
        attr.set(scale)

    @property
    def background_data(self):
        """
        Returns:
            path, position and scale of the background image in the graph view.
        """
        return self.background_path, self.background_pos, self.background_scale
        # path = self.background_path
        # if not path:
        #     LOGGER.info(f'Unable to get any background_path from: {self}')
        #     return
        #
        # pos = self.background_pos
        # if pos is None:
        #     pos = Vector2(0, 0)  # set pos to default
        #
        # scale = self.background_scale
        # if scale is None:
        #     scale = 1.0  # set scale to default
        #
        # return path, pos, scale

    # Elements
    @property
    def rig_root_grp(self) -> Transform:
        return self.get_single(RootLimbAttribute.RIG_ROOT_GRP)

    @property
    def limbs_grp(self) -> Transform:
        return self.get_single(RootLimbAttribute.LIMBS_GRP)
    @property
    def msh_grp(self) -> Transform:
        return self.get_single(LimbAttribute.MSH_GRP)

    @property
    def global_mod_grps(self) -> List[Transform]:
        return self.elements.get_multi(RootLimbAttribute.GLOBAL_MOD_GRPS)

    @property
    def protected_groups(self) -> List[Transform]:
        return self.elements.get_multi(LimbAttribute.PROTECTED_ELEMENTS)

    @property
    def guides_grp(self) -> Transform:
        return self.get_single(LimbAttribute.GUIDES_GRP)

    @property
    def left_handed_guides_grp(self) -> Transform:
        return self.get_single(LimbAttribute.LEFT_HANDED_GUIDES_GRP)

    @property
    def guide_joints_grp(self) -> Transform:
        return self.get_single(LimbAttribute.GUIDE_JOINTS_GRP)

    @property
    def left_handed_guide_joints_grp(self) -> Transform:
        return self.get_single(LimbAttribute.LEFT_HANDED_GUIDE_JOINTS_GRP)

    @property
    def left_handed_guide_joints_parent(self):
        return self.left_handed_guide_joints_grp

    @property
    def guide_locks_grp(self) -> Transform:
        return self.get_single(LimbAttribute.GUIDE_LOCKS_GRP)

    @property
    def guide_helpers_grp(self) -> Transform:
        return self.get_single(LimbAttribute.GUIDE_HELPERS_GRP)

    @property
    def skin_grp(self) -> Transform:
        return self.get_single(LimbAttribute.SKIN_GRP)

    @property
    def remote_skin_grp(self):
        return self.get_single(LimbAttribute.REMOTE_SKIN_GRP)

    @property
    def blend_skin_grp(self):
        return self.get_single(LimbAttribute.BLEND_SKIN_GRP)

    @property
    def anim_grp(self) -> Transform:
        return self.get_single(LimbAttribute.ANIM_GRP)

    @property
    def fly_controller(self) -> Transform:
        fk_anims = self.fk_anims
        if fk_anims and len(fk_anims) > 2:
            return fk_anims[2]

    @property
    def last_root_controller(self) -> Transform:
        fk_anims = self.fk_anims
        if fk_anims:
            return fk_anims[-1]

    @property
    def global_scale_grp(self) -> Transform:
        return self.get_single(RootLimbAttribute.GLOBAL_SCALE_GRP)

    @property
    def all_anim_set(self) -> ObjectSet:
        return self.get_single(RootLimbAttribute.ALL_ANIM_SET)

    @all_anim_set.setter
    def all_anim_set(self, all_anim_set: ObjectSet):
        self.connect_single(all_anim_set, RootLimbAttribute.ALL_ANIM_SET)

    @property
    def global_scale_attr(self) -> Attribute:
        return self.global_scale_grp.sy

    @property
    def level_of_detail_attr(self):
        return pm.PyNode(f'{self.fk_anims[0]}.{LimbAttribute.LEVEL_OF_DETAIL}')

    @property
    def level_of_detail_grp(self):
        return self.get_single(RootLimbAttribute.LEVEL_OF_DETAIL_GRP)

    @property
    def lod1_attr(self):
        return pm.PyNode(f'{self.level_of_detail_grp}.'
                         f'{LimbAttribute.LEVEL_OF_DETAIL_1}')

    @property
    def lod2_attr(self):
        return pm.PyNode(f'{self.level_of_detail_grp}.'
                         f'{LimbAttribute.LEVEL_OF_DETAIL_2}')

    @property
    def lod3_attr(self):
        return pm.PyNode(f'{self.level_of_detail_grp}.'
                         f'{LimbAttribute.LEVEL_OF_DETAIL_3}')
    # end region

    # region Public Method
    def initialize(self, limb_settings):
        """Initialize limb from limb settings."""
        LOGGER.info(f'initializing: {self}')
        return RootLimbInitializer(self, limb_settings)

    def set_limbs_mode(self):
        hide_items(self.guides_grp, self.system_grp, self.anim_grp)
        show_items(self.limbs_grp, self.model)

    def set_guides_mode(self):
        """Show Guides and Hide limbs, system and anim groups."""
        hide_items(self.limbs_grp, self.system_grp, self.anim_grp)
        show_items(self.guides_grp, self.base_guide)

    def set_animation_mode(self):
        """
        Show Animation Controllers and Hide limbs, system and guides.
        """
        hide_items(self.limbs_grp, self.guides_grp, self.system_grp)
        show_items(self.anim_grp)

    def delete(self, recursive: bool=None, protected_groups: bool=None):
        """
        Delete current limb.
        Args:
            protected_groups: Set to True to delete protected groups.
            recursive: Set to True to recursively delete children limbs first.

        Returns:
            None
        """
        self._shared_delete(recursive)

        self.progress.run_progress_handlers()
    # end region
