import traceback
from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.joints import set_joint_side
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.rigging_node_types import RiggingNodeTypes
from smks_core.utils.maya.node_types import NodeTypes

from smks_core.utils.python.math_tools import is_close

from smks_core.utils.maya.attributes import add_attr, XFORM_ATTRIBUTES
from smks_core.utils.maya.attributes import lock_attributes
from smks_core.utils.maya.display import get_rgb_code_from_name
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.shaders import assign_lambert
from smks_core.utils.maya.shaders import create_shader
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.maya.xforms import get_distance_between_items, IDENTITY
from smks_core.utils.maya.xforms import get_end_position

from smks_core.rigging import create
from smks_core.rigging.script_curve import get_curve_dict_from_transforms

from smks_core.rigging.pymonk.builders.abstract_builder import\
    AbstractBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingGuidesError, FollowerError, \
    TipGuideError, UpGuideError, BaseGuideError, \
    MissingPymelLimbAttributeError, MissingGuideParentError, SegmentsError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property


class AbstractGuideBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = (AttributesEnum.GUIDES,
                          AttributesEnum.GUIDE_JOINTS,
                          AttributesEnum.GUIDE_SYSTEM_NODES)

    class GuideTypes:
        BASE = 'base'
        SPLIT = 'split'
        TIP = 'tip'
        UP = 'up'

    class GuideSides:
        CENTER = 'center'
        LEFT = 'left'
        RIGHT = 'right'

    class GuideColors:
        BASE = 'green'
        SPLIT = 'light blue'
        TIP = 'yellow'
        UP = 'orange'
        LOCKED = 'light grey'
        LOCK_LOC = 'red'
        CENTER = 'green'
        LEFT = 'light_blue'
        RIGHT = 'orange'

    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)

        # Settings attributes
        self.periodic = False
        self.plane_vertices = 3
        self.scale_ratio = 1.0
        self.tip = True
        self.up = True

        self.GUIDE_SHADER_NAME = 'guides_lambert'
        self.GUIDE_SHADER_ALPHA = (.922078,) * 3
        self.GUIDE_SHADER_INCANDESCENCE = (0.0324675, 0.0112143, 0)

        # property private attributes
        self._base_guides_shader = None
        self._split_guides_shader = None
        self._tip_guides_shader = None
        self._up_guides_shader = None

        self.side_overrides = []
        if len(self.limb_side_names) > 1:

            middle_index = self.limb_segments // 2
            side_index = 0
            for i in range(self.limb_segments):
                if i == middle_index:
                    side_index = 1
                self.side_overrides.append(self.limb_side_names[side_index])
                if side_index == 1:
                    side_index += 1

    base_guide = item_limb_property(AttributesEnum.BASE_GUIDE, None)
    tip_guide = item_limb_property(AttributesEnum.TIP_GUIDE, None)
    up_guide = item_limb_property(AttributesEnum.UP_GUIDE, None)
    base_guide_joint = item_limb_property(AttributesEnum.BASE_GUIDE_JOINT, None)

    @property
    def parent_guides(self):
        return self.parent_pymel_limb.get_guides()

    @property
    def parent_base_guide(self):
        return self.parent_pymel_limb.get_base_guide()

    @property
    def parent_tip_guide(self):
        return self.parent_pymel_limb.get_tip_guide()

    @property
    def parent_last_guide(self):
        return self.parent_guides[-1]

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

    def _set_guides_display_mode(self):
        visible = []
        try:
            visible.append(self.global_guides_root_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
        for grp in visible:
            grp.v.set(True)

        hidden = []
        try:
            hidden.append(self.global_anim_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
        try:
            hidden.append(self.global_msh_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
        try:
            hidden.append(self.global_system_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
        for grp in hidden:
            grp.v.set(False)

    def _init_guides_root_grp(self):
        try:
            pm.objExists(self.global_guides_root_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(f'{e}. Creating it.')
            self.global_guides_root_grp = self._create_global_group(
                'guides_root', parent=self.global_rig_root_grp)
            pm.lockNode(self.global_guides_root_grp, lock=True)

    def _init_guide_helpers_grp(self):
        try:
            pm.objExists(self.guide_helpers_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(f'{e}. Creating it.')
            self.guide_helpers_grp = self._create_global_group(
                'guide_helpers', parent=self.global_guides_root_grp)
            self.guide_helpers_grp.overrideEnabled.set(1)
            self.guide_helpers_grp.overrideDisplayType.set(2)
            pm.lockNode(self.guide_helpers_grp, lock=True)

    def _init_guides_grp(self):
        try:
            pm.objExists(self.guides_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(f'{e}. Creating it.')
            self.guides_grp = self._create_global_group(
                'guides', parent=self.global_guides_root_grp)
            pm.lockNode(self.guides_grp, lock=True)

    def _init_guide_joints_grp(self):
        try:
            pm.objExists(self.guide_joints_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(f'{e}. Creating it.')
            self.guide_joints_grp = self._create_global_group(
                'guide_joints', parent=self.global_guides_root_grp)
            pm.lockNode(self.guide_joints_grp, lock=True)

    def _init_guide_locks_grp(self):
        try:
            pm.objExists(self.guide_locks_grp)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(f'{e}. Creating it.')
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

    def _check_existing_guides(self):
        """
        Check if some guides connected to PymelLimb already exist.
        :raises:
            ExistingGuidesError: if some guides already exist for Limb.
        """
        LOGGER.info('Checking existing guides...')
        if self.guides:
            raise ExistingGuidesError(f'Some guides already exist for Limb'
                                      f' {self.label}.')

    @staticmethod
    def _is_tip_guide(item):
        """
        Check the source connections from the limb_part_label attribute and
        verify that it's plugged into a tip_guide attribute.
        :param item: item to verify as a tip_guide.
        :type item: pm.Transform
        :return: True if connected to a tip_guide attribute
        :rtype: bool
        """
        return pm.listConnections(
            item.limb_part_label, s=True, d=False, p=True)[0].attrName() \
            == AttributesEnum.TIP_GUIDE

    @classmethod
    def _set_follower_display(cls, parent_tip_guide):
        """
        Define given parent_tip_guide as a follower, which means that user
        won't able to directly interact with it.
        :param parent_tip_guide: parent limbs's tip_guide.
        :type parent_tip_guide: pm.Transform
        """
        if not cls._is_tip_guide(parent_tip_guide):
            raise TipGuideError(f'Expected a tip guide, got: '
                                f'{parent_tip_guide}')

        initial_value = parent_tip_guide.radius.get()
        parent_tip_guide.radius.set(initial_value * .5)
        for shape in parent_tip_guide.getShapes():
            shape.overrideEnabled.set(1)
            shape.overrideDisplayType.set(2)

    def _get_parent_limb_guide(self):
        """
        :return: best parent's guide tip_guide if exists, else, last_guide
        :rtype: Pymel instance of parent limbs guide node
        """
        LOGGER.info('Getting parent limbs guide...')
        if not self.parent_pymel_limb:
            guides_grp = self.guides_grp
            LOGGER.info(f'Returning guides_grp: {guides_grp} because '
                         f'self.parent_pymel_limb is: {self.parent_pymel_limb}')
            return guides_grp
        parent_guide = self.parent_base_guide
        LOGGER.info(f'parent_guide: {parent_guide}')
        if parent_guide is None:
            LOGGER.info(f'    parent_guide is None.')
            parent_guide = self.parent_base_guide
            LOGGER.info(f'    parent_guide: {parent_guide}')
        else:
            # if parent has only one child, then set it to follow mode
            LOGGER.info(f'self.parent_pymel_limb.auto_follow.get(): '
                        f'{self.parent_pymel_limb.auto_follow.get()})')
            if len(self.parent_pymel_limb.get_children()) == 1 and \
                    self.parent_pymel_limb.auto_follow.get():
                parent_tip_guide = self.parent_tip_guide
                try:
                    LOGGER.info(f'Adding parent_pymel_limb follower '
                                 f'{self.parent_pymel_limb}...')
                    self.pymel_limb.add_follower(self.parent_pymel_limb)
                except FollowerError as e:
                    LOGGER.warning(str(e))
                LOGGER.info(f'Setting follower display on {parent_tip_guide}')
                self._set_follower_display(parent_tip_guide)
                # parent leader_base_guide to follower_base_guide
                # parent_guide = parent_guide.getParent()
        return parent_guide

    def _get_side_override(self, i):
        """
        Get side override base on guide index i
        :param i: guide index (position of the guide in the creation)
        :type i: int
        :return: either a side name, or None
        :rtype: str, None
        """
        side_overrides = self.side_overrides
        try:
            return side_overrides[i] if side_overrides else None
        except IndexError as e:
            LOGGER.warning(str(e))
            return None

    def _create_guide_node(self, i, parent, radius=1.0):
        """
        Create a single guide node and connect it to the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limbs has.
        :param i: new guide's index (e.g.: 0 for base guide)
        :type i: int
        :param parent: new guide's parent transform
        :type parent: pm.Transform
        :param radius: new guide radius value
        :type radius: float
        :return: newly created guide node's transform
        :rtype: pm.Transform
        """
        if not parent:
            raise MissingGuideParentError(f'Expected a parent guide, for new '
                                          f'{self.pymel_limb} guide, got: '
                                          f'{parent}.')

        LOGGER.debug(f'Creating guide node from {self.pymel_limb}')
        LOGGER.debug(f'i: {i}')
        LOGGER.debug(f'parent: {parent}')
        LOGGER.debug(f'radius: {radius}')
        limb_segments = self.limb_segments
        side_override = self._get_side_override(i)
        extra_part = self._get_base_or_split_node_extra_part(i, side_override)
        LOGGER.debug(f'extra_part: {extra_part}')
        print(traceback.print_exc())
        name_kwargs = self.name_args.copy()
        name_kwargs['extra_part'] = extra_part
        if side_override:
            name_kwargs['side'] = side_override
        guide = create.guide(parent=parent, scale=[1, ] * 3, **name_kwargs)
        guide.radius.set(radius)
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        if not i:
            self.base_guide = guide
            self._place_base_guide()
            LOGGER.debug(f'Created self.base_guide: {self.base_guide}')
        elif i == limb_segments:
            self.tip_guide = guide
            LOGGER.debug(f'Created self.tip_guide: {self.tip_guide}')
        elif i == limb_segments + 1:
            self.up_guide = guide
            LOGGER.debug(f'Created self.up_guide: {self.up_guide}')
        else:
            LOGGER.debug(f'Created split_guide: {guide}')
        self._set_guide_color(guide, side=side_override)
        return guide

    def _get_base_or_split_node_extra_part(self, i, side_override):
        """

        :param i:
        :type i: int
        :param side_override:
        :type side_override: str
        :return:
        :rtype: str
        """
        limb_segments = self.limb_segments
        half = limb_segments // 2
        if i == 0 and limb_segments == 1:
            return ''
        if i == self.limb_segments:
            return 'tip'
        elif i == self.limb_segments + 1:
            return 'up'
        if not side_override:
            return str(i + 1)
        if i == half:
            return ''
        if limb_segments == 3:
            return ''
        elif i > half:
            return str(half - (i - half) + 1)
        else:
            return str(i + 1)

    def _create_guides(self):
        tip = self.tip
        up = self.up
        assert isinstance(tip, bool), (f'Expected a boolean tip argument, got: {tip} of type '
                                       f'{type(tip)}')
        assert isinstance(up, bool), (f'Expected a boolean up argument, got: {up} of type '
                                      f'{type(up)}')

        LOGGER.info(f'Creating guides for {self}...')
        limb_segments = self.limb_segments

        guides_range = limb_segments + tip + up  # add 2 for tip and up (if both are True)
        for i in range(guides_range):
            parent = self.guides[0] if i else self._get_parent_limb_guide()
            LOGGER.info(f'parent: {parent}')
            if i >= limb_segments:
                LOGGER.info('Getting parent from self.base_guide...')
                LOGGER.info(f'self.base_guide: {self.base_guide}')
                parent = self.base_guide
                LOGGER.info(f'parent: {parent}')
            if not parent:
                raise MissingGuideParentError(f'Expected a parent guide, for new {self.pymel_limb} '
                                              f'guide, got: {parent}.')
            radius = (0.75 if i else 1) * self.scale_ratio
            self._create_guide_node(i, parent, radius=radius)

    def _create_guide_joint(self, i, parent=None, matrix=IDENTITY,
                            pymonk_type=AttributesEnum.GUIDE_JOINTS):
        """
        Create a joint named after self.label and self.side
        :param i: extra string to be added to the name after side and
        limb_name
        :type i: int
        :param parent: optional transform parent (optional)
        :type parent: pm.Transform
        :param matrix: optional matrix so the item is created with a specific
        transformation
        :type matrix: list, tuple
        :param pymonk_type: type of PymelLimb element to be connected
        to. Default is AttributesEnum.SKIN_JOINTS (optional)
        :type pymonk_type: str
        :return: joint node
        :rtype: pm.nt.Joint
        """
        _name_args = dict(self.naming_args)
        try:
            side_override = self.side_overrides[i] if self.side_overrides \
                else None
            if side_override:
                _name_args['side'] = side_override
        except IndexError as e:
            LOGGER.warning(str(e))
            side_override = None
        LOGGER.info(f'self.pymel_limb: {self.pymel_limb}')
        LOGGER.info(f'side_override: {side_override}')
        extra_part = self._get_base_or_split_node_extra_part(
            i, side_override=side_override)
        LOGGER.info(f'extra_part: {extra_part}')

        guide_joint = create.base_joint(matrix=matrix, extra_part=extra_part,
                                        parent=parent, **_name_args)
        # set_joint_side(guide_joint, side_override)

        self.pymel_limb.connect_multi_element(guide_joint, pymonk_type)
        if not i:
            self.base_guide_joint = guide_joint
        return guide_joint

    def _constrain_pymel_limb(self):
        LOGGER.info('Constraint PymelLimb...')
        # matrix_constraint(self.base_guide, self.pymel_limbs)
        pm.parentConstraint(self.base_guide, self.pymel_limb)

    def _get_guide_type(self, guide):
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        :param guide: guide transform
        :type guide: pm.Transform
        :return: color name
        :rtype: str
        """
        if not guide:
            raise ValueError(f'Expected a guide, got: {guide}')

        LOGGER.debug(f'Checking if guide {guide} is self.base_guide '
                     f'{self.base_guide}...')
        if guide == self.base_guide:
            LOGGER.debug(f'{guide} == {self.base_guide}, '
                         f'returning self.GuideTypes.BASE '
                         f'{self.GuideTypes.BASE}')
            return self.GuideTypes.BASE
        try:
            LOGGER.debug(f'Checking if guide {guide} is self.tip_guide '
                         f'{self.tip_guide}...')
            if guide == self.tip_guide:
                LOGGER.debug(f'{guide} == {self.tip_guide}, '
                             f'returning self.GuideTypes.TIP '
                             f'{self.GuideTypes.TIP}')
                return self.GuideTypes.TIP
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
        try:
            LOGGER.debug(f'Checking if guide {guide} is self.up_guide '
                         f'{self.up_guide}...')
            if guide == self.up_guide:
                LOGGER.debug(f'{guide} == {self.up_guide}, '
                             f'returning self.GuideTypes.UP '
                             f'{self.GuideTypes.UP}')
                return self.GuideTypes.UP
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))

        LOGGER.debug(f'Assuming guide {guide} is a split_guide.')
        return self.GuideTypes.SPLIT

    @abstractmethod
    def _create_guide_joints(self):
        pass

    def _get_guide_color_from_type(self, guide_type):
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        :param guide_type: guide type name (base, split, up or tip)
        :type guide_type: str
        :return: color name
        :rtype: str
        """
        guide_colors = {self.GuideTypes.BASE: self.GuideColors.BASE,
                        self.GuideTypes.TIP: self.GuideColors.TIP,
                        self.GuideTypes.UP: self.GuideColors.UP,
                        self.GuideTypes.SPLIT: self.GuideColors.SPLIT}
        return guide_colors.get(guide_type)

    def _get_guide_color_from_side(self, guide_side):
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        :param guide_type: guide type name (base, split, up or tip)
        :type guide_type: str
        :return: color name
        :rtype: str
        """
        guide_colors = {self.GuideSides.CENTER: self.GuideColors.BASE,
                        self.GuideSides.LEFT: self.GuideColors.LEFT,
                        self.GuideSides.RIGHT: self.GuideColors.RIGHT}
        return guide_colors.get(guide_side)

    def _get_guide_shader(self, guide_type):
        """
        Get a guide shader base on guide_type
        :param guide_type: guide type name (base, split, up or tip)
        :type guide_type: str
        :return: guide shader
        :rtype: pm.Shader
        """
        guide_shaders = {self.GuideTypes.BASE: self.base_guides_shader,
                         self.GuideTypes.TIP: self.tip_guides_shader,
                         self.GuideTypes.UP: self.up_guides_shader,
                         self.GuideTypes.SPLIT: self.split_guides_shader,
                         self.GuideSides.CENTER: self.base_guides_shader,
                         self.GuideSides.RIGHT: self.up_guides_shader,
                         self.GuideSides.LEFT: self.split_guides_shader}
        return guide_shaders.get(guide_type)

    def _set_guide_color_from_type(self, guide):
        guide_type = self._get_guide_type(guide)
        LOGGER.debug(f'guide_type: {guide_type}')
        color = self._get_guide_color_from_type(guide_type)
        LOGGER.debug(f'color: {color}')
        shader = self._get_guide_shader(guide_type)
        LOGGER.debug(f'shader: {shader}')
        set_color(guide, color=color)
        assign_lambert(guide, shader, use_existing=True)

    def _set_color_from_side(self, guide, side):
        color = self._get_guide_color_from_side(side)
        shader = self._get_guide_shader(side)

        set_color(guide, color=color)
        assign_lambert(guide, shader, use_existing=True)

    def _set_guide_color(self, guide, side=None):
        """
        Assign both a wireframe (shape) color and a shader to the given guide. On three sides
        limbs a side should be provided.
        Args:
            guide:
            side: this argument is mandatory on three sides limbs such as the Mouth.

        Returns:

        """
        if self.limb_sides == 1:
            # use type to color guides on single sided limbs
            self._set_guide_color_from_type(guide)
        elif self.limb_sides == 3:
            # use side to color guides on three sided limbs
            self._set_color_from_side(guide, side=side)
        else:
            raise NotImplementedError(f'Expected a limb with either 1 or 3 sides, '
                                      f'got: {self.limb_sides}.')

    def _place_base_guide(self):
        """
        Place base guide.
        """
        pm.xform(self.base_guide, ws=True, t=self.base_position)

    def _get_node_position(self, start_position, direction_vector):
        LOGGER.debug('Getting node position...')
        LOGGER.debug(f'start_position: {start_position}')
        LOGGER.debug(f'direction_vector: {direction_vector}')
        end_position = get_end_position(
            start_position, direction_vector, self.length)
        LOGGER.debug(f'end_position: {end_position}')
        return end_position

    def _place_tip_and_up_guides(self):
        """
        Place tip and up guides.
        """
        base_p = self.base_position
        for guide, direc in ((self.tip_guide, self.direction),
                             (self.up_guide, self.up_direction)):
            pm.xform(guide, ws=True, t=self._get_node_position(base_p, direc))

    def _check_distance_between_guides(self, check_tol=0.0001):
        """
        # TMP DEBUG - check distance between base and tip
        """
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        length = self.length
        pymel_limb = self.pymel_limb
        for guide, label in ((tip_guide, 'tip'), (up_guide, 'up')):
            if guide:
                distance = get_distance_between_items(base_guide, guide)
                if not is_close(distance, length, rel_tol=check_tol):
                    raise ValueError(f'Expected a distance of length {length} '
                                     f'between {pymel_limb} base and {label} '
                                     f'guide, got {distance}.')

    def _create_arc_length_dimension_node(self, curve_transform, curve_shape,
                                          i):
        """
        Create an arcLengthDimension node to evaluate the distance between
        curve start and specific vertex i.
        :param curve_shape: nurbsCurve shape
        :type curve_shape: pm.NurbsCurve
        :param i: vertex index (U parameter)
        :type i: int
        :return: Arc length dimension node
        :rtype: pm.ArcLengthDimension
        """
        LOGGER.debug(f'Creating arcLengthDimension {i}...')
        LOGGER.debug(f'curve_transform {curve_transform}')
        LOGGER.debug(f'curve_shape {curve_shape}')
        arc_length = self._create_node(
            NodeTypes.ARC_LENGTH_DIMENSION, extra_part=f'{i}',
            parent=curve_transform,
            pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
        arc_length.uParamValue.set(i)
        pm.connectAttr(curve_shape.worldSpace[0], arc_length.nurbsGeometry)
        arc_length.v.set(False)
        return arc_length

    def _create_curve(self, *args,
                      pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES, **kwargs):
        return super()._create_curve(
            *args, pymonk_type=pymonk_type, **kwargs)

    def _create_curve_from_guides(self, guides):
        """
        :param guides: set of guides
        :type guides: set
        :return: guide curve
        :rtype: pm.nt.Transform
        """

        curve_kwargs = get_curve_dict_from_transforms(guides)
        nurbs_curve = self._create_curve(name='guide', periodic=self.periodic,
                                         **curve_kwargs)
        curve_shape = nurbs_curve.getShape(type=MayaShapes.NURBS_CURVE)
        # connect nurbs point with guide world space position
        arc_length_nodes = []
        for i, guide in enumerate(guides):
            locator_shapes = guide.getShapes(type=MayaShapes.LOCATOR)
            pm.connectAttr(locator_shapes[0].worldPosition[0],
                           curve_shape.controlPoints[i])
            if i:
                arc_length_nodes.append(
                    self._create_arc_length_dimension_node(nurbs_curve,
                                                           curve_shape, i))

        if arc_length_nodes:
            total_length = arc_length_nodes[-1]
            for i, arc_length_node in enumerate(arc_length_nodes[:-1]):
                extra_part = f'length{i}'
                md = self._create_node(
                    NodeTypes.MULTIPLY_DIVIDE, extra_part=extra_part,
                    pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
                md.operation.set(2)
                guide = guides[i + 1]
                length_ratio_attr = add_attr(guide, 'double', ln='length_ratio')
                mdl = self._create_node(
                    NodeTypes.MULT_DOUBLE_LINEAR, extra_part=extra_part,
                    pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
                pm.connectAttr(arc_length_node.arcLength, md.input1X)
                pm.connectAttr(total_length.arcLength, md.input2X)
                pm.connectAttr(md.outputX, mdl.input1)
                mdl.input2.set(100)
                pm.connectAttr(mdl.output, length_ratio_attr)

        pm.parent(nurbs_curve, self.guide_helpers_grp)

        return nurbs_curve

    def _create_guide_curve(self):
        """
        Create a nurbs curve with as many points as there are guides in
        self.guides
        :return: NurbsCurve transform
        :rtype: pn.nt.Transform
        :raise LimbLengthError: if self.limb_segments is not at least equals 2
        """
        LOGGER.info('Creating guide_curve...')
        if len(self.guides) < 2:
            raise SegmentsError('Guide curve can only be created on limbs '
                                'guide with 2 or more nodes.')
        # define the set of guides (depending on periodic mode)
        guides = self.guides if self.periodic else self.guides[:-1]

        if len(guides) < 3 and self.periodic:
            raise SegmentsError(f'Expected at least 3 guides to create '
                                f'periodic curve, got {len(guides)}.')

        # create nurbs curve with 1 point for each guide
        self._create_curve_from_guides(guides=guides)

    def _create_plane(self, side=None, extra_part=''):
        base_guide = self.base_guide
        tip_guide = self.tip_guide
        up_guide = self.up_guide
        vertices = self.plane_vertices
        if not base_guide:
            raise BaseGuideError(f'Expected a base_guide, got: {base_guide}.')
        if not tip_guide:
            raise TipGuideError(f'Expected a tip_guide, got: {tip_guide}.')
        if not up_guide:
            raise UpGuideError(f'Expected an up_guide, got {up_guide}.')

        core_name = self.pymel_limb.label
        # force xform output into a tuple to be able to run set in the entire
        # list afterwards

        plane_points = [(0, 0, 0), ] * vertices
        plane_name = self.naming_convention.get_name(
            core_name, RiggingNodeTypes.SYSTEM_MSH, side=side,
            extra_part=extra_part)

        poly_plane, poly_create_node = pm.polyCreateFacet(
            n=plane_name, p=plane_points)
        poly_plane = pm.PyNode(poly_plane)
        poly_create_node = pm.PyNode(poly_create_node)
        poly_shape = poly_plane.getShape(type=NodeTypes.MESH)
        if vertices == 3:
            for i, guide in enumerate([self.base_guide, self.tip_guide,
                                       self.up_guide]):
                locator_shape = guide.getShape(type=NodeTypes.LOCATOR)
                pm.connectAttr(locator_shape.worldPosition[0],
                               poly_shape.pnts[i])
        elif vertices == 4:
            settings = ((None, None, None),
                        (-1, -1, None),
                        (-1, -1, 1),
                        (1, 1, 1))
            for i, factors in enumerate(settings):
                if i == 0:
                    locator_shape = self.up_guide.getShape(
                        type=NodeTypes.LOCATOR)
                    pm.connectAttr(locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                else:
                    extra_part = f'{extra_part}square_corner{i}'
                    square_locator = create.locator(
                        core_name=self.label,
                        side=self.side_name,
                        parent=self.base_guide,
                        naming_convention=self.naming_convention,
                        extra_part=extra_part)
                    square_locator_shape = square_locator.getShape()
                    pm.connectAttr(square_locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                    md_type = NodeTypes.MULTIPLY_DIVIDE
                    square_md = pm.createNode(
                        md_type, n=self.naming_convention.get_name(
                            core_name=self.label,
                            item_type=md_type,
                            side=self.side_name,
                            extra_part=extra_part)
                    )
                    pm.connectAttr(self.up_guide.tx, square_md.input1X)
                    pm.connectAttr(self.up_guide.ty, square_md.input1Y)
                    if factors[2] is None:
                        pm.connectAttr(self.up_guide.tz, square_md.input1Z)
                        square_md.input2.set(factors[0], factors[1], 1)
                    else:
                        pm.connectAttr(self.tip_guide.tz, square_md.input1Z)
                        square_md.input2.set(*factors)
                    pm.connectAttr(square_md.output, square_locator.t)
                    self.pymel_limb.connect_multi_element(
                        square_locator, AttributesEnum.GUIDE_SYSTEM_NODES)

        else:
            raise ValueError(f'Expected 3 or 4 vertices, got: {vertices}.')

        lambert_shader = assign_lambert(
            [poly_plane, ], self.GUIDE_SHADER_NAME, use_existing=True)
        lambert_shader.transparency.set(self.GUIDE_SHADER_ALPHA)
        lambert_shader.incandescence.set(self.GUIDE_SHADER_INCANDESCENCE)
        pm.parent(poly_plane, self.guide_helpers_grp)
        self.pymel_limb.connect_multi_element(poly_plane,
                                              AttributesEnum.GUIDE_SYSTEM_NODES)

        return poly_plane

    @abstractmethod
    def build(self):
        pass

    def post_create(self):
        LOGGER.info('post_create...')
        # restore leader connections
        leader_pymel_limb = self.pymel_limb.get_leader()
        if leader_pymel_limb and self.tip_guide:
            LOGGER.debug(f'{self.pymel_limb} has a leader: {leader_pymel_limb}.')
            new_best_parent = self.base_guide
            pm.parent(self.tip_guide, new_best_parent)
            LOGGER.debug(f'Adding parent constraint from {leader_pymel_limb} to '
                         f'{self.tip_guide}.')
            pm.parentConstraint(leader_pymel_limb, self.tip_guide)
            if leader_pymel_limb.get_guides():
                self._set_follower_display(self.tip_guide)
                # parent leader_base_guide to follower_base_guide
                pm.parent(leader_pymel_limb.get_base_guide(), new_best_parent)

        # restore follower connections
        try:
            followers = self.pymel_limb.get_followers()
            if followers:
                LOGGER.debug(f'{self} has followers:')
                for follower in followers:
                    LOGGER.debug(f'    - {follower}')
                    follower_tip_guide = follower.get_tip_guide()
                    LOGGER.debug('Adding parent constraint...')
                    pm.parentConstraint(self.pymel_limb, follower_tip_guide)
                    # matrix_constraint(self.pymel_limbs, follower_tip_guide)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))

        self.root.v.set(0)
