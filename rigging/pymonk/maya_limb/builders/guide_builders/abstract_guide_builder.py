from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.abstract_builder \
    import AbstractBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


from smks_core.utils.maya import XFORM_ATTRIBUTES
from smks_core.utils.maya.display import get_rgb_code_from_name

from smks_core.utils.maya.attributes import lock_attributes
from smks_core.utils.maya.shaders import create_shader


class AbstractGuideBuilder(AbstractBuilder):
    class GuideColors:
        BASE = 'green'
        SPLIT = 'light blue'
        TIP = 'yellow'
        UP = 'orange'
        LOCKED = 'light grey'
        LOCK_LOC = 'red'

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self._base_guides_shader = None
        self._split_guides_shader = None
        self._tip_guides_shader = None
        self._up_guides_shader = None

    global_guides_root_grp = item_root_limb_property('guides_root_grp', None)
    guides_grp = item_root_limb_property('guides_grp', None)
    guide_helpers_grp = item_root_limb_property('guide_helpers_grp', None)
    guide_joints_grp = item_root_limb_property('guide_joints_grp', None)
    guide_locks_grp = item_root_limb_property('guide_locks_grp', None)

    @property
    def guides(self):
        return self.pymel_limb.get_guides()

    @property
    def base_guide(self):
        return self.pymel_limb.get_base_guide()

    @property
    def split_guides(self):
        return self.pymel_limb.get_split_guides()

    @property
    def tip_guide(self):
        return self.pymel_limb.get_tip_guide()

    @property
    def up_guide(self):
        return self.pymel_limb.get_up_guide()

    @property
    def guide_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.GUIDE_JOINTS)

    @property
    def split_guide_joints(self):
        return self.pymel_limb.get_split_guide_joints()

    @property
    def base_guides_shader(self):
        if self._base_guides_shader is None:
            self._base_guides_shader = self._create_guide_shader(
                'base', self.GuideColors.BASE)
        return self._base_guides_shader

    @property
    def split_guides_shader(self):
        if self._split_guides_shader is None:
            self._split_guides_shader = self._create_guide_shader(
                'split', self.GuideColors.SPLIT)
        return self._split_guides_shader

    @property
    def tip_guides_shader(self):
        if self._tip_guides_shader is None:
            self._tip_guides_shader = self._create_guide_shader(
                'tip', self.GuideColors.TIP)
        return self._tip_guides_shader

    @property
    def up_guides_shader(self):
        if self._up_guides_shader is None:
            self._up_guides_shader = self._create_guide_shader(
                'up', self.GuideColors.UP)
        return self._up_guides_shader

    @staticmethod
    def _create_guide_shader(core_name, color):
        shader_name = f'{core_name}_guide_lambert'
        guide_shader, guide_shading_engine = create_shader(
            shader_type='lambert', shader_name=shader_name, use_existing=True)
        guide_shader.incandescence.set(get_rgb_code_from_name(color))
        guide_shader.transparency.set([1, 1, 1])
        return shader_name

    @staticmethod
    def _lock_item_xforms(item):
        xform_attrs = list(XFORM_ATTRIBUTES)
        xform_attrs.append('v')
        # if exception_attr:
        #     xform_attrs.remove(exception_attr)
        lock_attributes([f'{item}.{a}' for a in xform_attrs])

    @staticmethod
    def _unlock_item_xforms(item):
        xform_attrs = list(XFORM_ATTRIBUTES)
        xform_attrs.append('v')
        # if exception_attr:
        #     xform_attrs.remove(exception_attr)
        lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=False)

    @staticmethod
    def set_maya_to_guide_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsSurface=True)

    def _set_guides_display_mode(self):
        visible = (self.global_guides_root_grp, )
        for grp in visible:
            grp.v.set(True)
        hidden = (self.global_anim_grp, self.global_msh_grp,
                  self.global_system_grp)
        for grp in hidden:
            grp.v.set(False)

    def _init_guides_root_grp(self):
        try:
            pm.objExists(self.global_guides_root_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.global_guides_root_grp = self._create_global_group(
                'guides_root', parent=self.global_rig_root_grp)
            pm.lockNode(self.global_guides_root_grp, lock=True)

    def _init_guide_helpers_grp(self):
        try:
            pm.objExists(self.guide_helpers_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.guide_helpers_grp = self._create_global_group(
                'guide_helpers', parent=self.global_guides_root_grp)
            self.guide_helpers_grp.overrideEnabled.set(1)
            self.guide_helpers_grp.overrideDisplayType.set(2)
            pm.lockNode(self.guide_helpers_grp, lock=True)

    def _init_guides_grp(self):
        try:
            pm.objExists(self.guides_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.guides_grp = self._create_global_group(
                'guides', parent=self.global_guides_root_grp)
            pm.lockNode(self.guides_grp, lock=True)

    def _init_guide_joints_grp(self):
        try:
            pm.objExists(self.guide_joints_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.guide_joints_grp = self._create_global_group(
                'guide_joints', parent=self.global_guides_root_grp)
            pm.lockNode(self.guide_joints_grp, lock=True)

    def _init_guide_locks_grp(self):
        try:
            pm.objExists(self.guide_locks_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(f'{e}. Creating it.')
            self.guide_locks_grp = self._create_global_group(
                'guide_locks', parent=self.global_guides_root_grp)
            pm.lockNode(self.guide_locks_grp, lock=True)

    def _init_guides_global_groups(self):
        self._init_global_rig_root_grp()
        self._init_guides_root_grp()
        self._init_guides_grp()
        self._init_guide_joints_grp()
        self._init_guide_helpers_grp()
        self._init_guide_locks_grp()

    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
