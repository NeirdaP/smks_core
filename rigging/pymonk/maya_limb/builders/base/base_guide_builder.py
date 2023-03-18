import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.builders.base.base_builder import \
    BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MirrorPymelLimbError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.utils.maya import XFORM_ATTRIBUTES
from smks_core.utils.maya.display import set_color, get_rgb_code_from_name

from smks_core.rigging import create, DEFAULT_TRANSFORM_TYPE
from smks_core.utils.maya.attributes import lock_attributes
from smks_core.utils.maya.shaders import create_shader, assign_lambert


class BaseGuideBuilder(BaseBuilder):
    class GuideColors:
        BASE = 'green'
        SPLIT = 'light blue'
        TIP = 'yellow'
        UP = 'orange'
        LOCKED = 'light grey'
        LOCK_LOC = 'red'

    def __init__(self, pymel_limb, limb_settings):
        super(BaseGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self._base_guides_shader = None
        self._split_guides_shader = None
        self._tip_guides_shader = None
        self._up_guides_shader = None

    guides_root_grp = item_root_limb_property('guides_root_grp', None)
    guides_grp = item_root_limb_property('guides_grp', None)
    guide_helpers_grp = item_root_limb_property('guide_helpers_grp', None)
    guide_joints_grp = item_root_limb_property('guide_joints_grp', None)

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

    def _create_guide_joints(self):
        raise NotImplementedError(
            'Please implement _create_guide_joints method.')

    def _create_guide_controllers(self):
        raise NotImplementedError(
            'Please implement _create_guide_controllers method.')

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

    def _get_guide_color(self, guide):
        if guide == self.base_guide:
            return self.GuideColors.BASE
        elif guide == self.tip_guide:
            return self.GuideColors.TIP
        elif guide == self.up_guide:
            return self.GuideColors.UP
        else:
            return self.GuideColors.SPLIT

    def _set_guide_color(self, guide):
        set_color(guide, color=self._get_guide_color(guide))
        assign_lambert(guide, self._get_guide_shader(guide), use_existing=True)

    def _get_guide_shader(self, guide):
        if guide == self.base_guide:
            return self.base_guides_shader
        elif guide == self.tip_guide:
            return self.tip_guides_shader
        elif guide == self.up_guide:
            return self.up_guides_shader
        else:
            return self.split_guides_shader

    def lock_guide(self, guide):
        """

        :param guide:
        :type guide:
        :return:
        :rtype:
        """
        LOGGER.info(f'Locking guide {guide}...')
        # lock_item = create.locator(guide,
        #                            matrix=pm.xform(guide, q=True, ws=True,
        #                                            matrix=True),
        #                            parent=None,
        #                            extra_part='lock',
        #                            transform_type=DEFAULT_TRANSFORM_TYPE)
        lock_item = create.controller(guide,
                                      matrix=pm.xform(guide, q=True, ws=True,
                                                      matrix=True),
                                      parent=None,
                                      extra_part='lock',
                                      scale=(guide.radius.get() * .75,) * 3,
                                      shape_preset=ShapePresets.AXES_CTR,
                                      line_width=PymonkEnum.CONTROLLER_WIDTH,
                                      transform_type=DEFAULT_TRANSFORM_TYPE)
        pm.parentConstraint(lock_item, guide)

        self._lock_item_xforms(guide)
        set_color(lock_item, self.GuideColors.LOCK_LOC)
        set_color(guide, self.GuideColors.LOCKED)

    def unlock_guide(self, guide):
        """

        :param guide:
        :type guide:
        :return:
        :rtype:
        """
        LOGGER.info(f'Unlocking guide {guide}...')
        constraints = set(pm.listConnections(
            s=True, d=False, type='constraint'))

        source_connections = set(
            pm.listConnections(constraints, s=True, d=False, type='transform'))
        LOGGER.info(f'source_connections: {source_connections}')
        dest_connections = set(
            pm.listConnections(constraints, s=False, d=True, type='transform'))
        LOGGER.info(f'dest_connections: {dest_connections}')
        transform = source_connections.difference(dest_connections)
        LOGGER.info(f'transform: {transform}')
        if not transform:
            raise RuntimeError('Unable to identify any lock locator '
                               f'constraining guide {guide}')
        matrix = pm.xform(guide, q=True, ws=True, matrix=True)
        pm.delete(transform)

        self._set_guide_color(guide)
        self._unlock_item_xforms(guide)
        pm.xform(guide, ws=True, matrix=matrix)

    def mirror_limb_guides(self, mirror_pymel_limb, mirror_vector=(-1, 1, 1)):
        pymel_limb = self.pymel_limb
        if mirror_pymel_limb == pymel_limb:
            raise MirrorPymelLimbError('Expected a mirror_pymel_limb different'
                                       f'from pymel_limb ({pymel_limb}), '
                                       f'got {mirror_pymel_limb}.')
        source_guides = pymel_limb.get_guides_for_placement()
        destination_guides = mirror_pymel_limb.get_guides_for_placement()
        for source_guide, destination_guide in zip(source_guides,
                                                   destination_guides):
            LOGGER.debug(f'Mirroring source_guide: {source_guide} -> '
                        f'destination_guide: {destination_guide}')

            source_position = pm.xform(source_guide, q=True, ws=True, t=True)
            pm.xform(destination_guide, ws=True, t=[a * b for a, b in zip(
                source_position, mirror_vector)])
        # message = 'Mirror limb guides complete'
        # return message

    def store_split_guides_matrices(self):
        split_guides = self.split_guides
        LOGGER.info(f'Storing matrices from {len(split_guides)} split_guides '
                    f'...')
        for i, guide in enumerate(split_guides):
            LOGGER.info(f'guide: {guide}')
            matrix = pm.xform(guide, q=True, ws=True, m=True)
            LOGGER.info(f'matrix: {matrix}')
            memory_locator = self._create_locator(
                f'guide_{i + 2}_memory',
                pymonk_type=AttributesEnum.GUIDES_MEMORY)
            pm.xform(memory_locator, ws=True, matrix=matrix)

    @staticmethod
    def set_maya_to_guide_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsSurface=True)

    def create(self):
        raise NotImplementedError('Please implement create method.')
