import traceback
from abc import abstractmethod
from typing import List

import pymel.core as pm
from pymel.core.nodetypes import (Transform, Joint, ArcLengthDimension,
                                  NurbsCurve, ShadingEngine)

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.attributes.set.pymel import hide_items, show_items
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.display import get_rgb_code_from_name
from smks_core.maya.display import set_color
from smks_core.maya.create.guide import create_guide
from smks_core.maya.create.locator import create_locator
from smks_core.maya.shaders import assign_lambert
from smks_core.maya.shaders import create_shader
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.nodes.xforms.pymel import (get_distance_between_items,
                                               create_base_joint)

from smks_core.maya.rigging.script_curve import get_curve_dict_from_transforms

from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder
from smks_core.pymonk.enums.guides_enum import GuideTypes
from smks_core.pymonk.exceptions import (
    ExistingGuidesError, FollowerError, TipGuideError, UpGuideError,
    BaseGuideError, MissingLimbModelAttributeError, MissingGuideParentError,
    SegmentsError, LimbModelMultiAttributeError, )
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry

from smks_core.python.math_tools import is_close, get_end_position


class _AbstractGuideBuilder(AbstractBuilder):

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.deletable_attributes.update({
            AttributeRegistry.FOLLOWERS,
            AttributeRegistry.GLOBAL_GUIDE_GRPS,
            AttributeRegistry.GUIDES_GRP,
            AttributeRegistry.GUIDE_JOINTS_GRP,
            AttributeRegistry.GUIDES,
            AttributeRegistry.GUIDE_JOINTS,
            AttributeRegistry.GUIDE_HELPERS_GRP,
            AttributeRegistry.GUIDE_LOCKS_GRP,
            AttributeRegistry.GUIDE_SYSTEM_NODES})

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
        side_names = self.limb.side_names
        if len(side_names) > 1:
            segments = self.limb.segments
            middle_index = segments // 2
            side_index = 0
            for i in range(segments):
                if i == middle_index:
                    side_index = 1
                self.side_overrides.append(side_names[side_index])
                if side_index == 1:
                    side_index += 1

    # base_guide = item_limb_property(AttributeRegistry.BASE_GUIDE, None)
    # tip_guide = item_limb_property(AttributeRegistry.TIP_GUIDE, None)
    # up_guide = item_limb_property(AttributeRegistry.UP_GUIDE, None)
    # base_guide_joint = item_limb_property(AttributeRegistry.BASE_GUIDE_JOINT,
    #                                       None)
    # guides_grp = item_root_limb_property(AttributeRegistry.GUIDES_GRP, None)

    # @property
    # def parent_guides(self):
    #     return self.limb.parent.elements.guides
    #
    # @property
    # def parent_base_guide(self):
    #     return self.limb.parent.elements.base_guide
    #
    # @property
    # def parent_tip_guide(self):
    #     return self.limb.parent.elements.tip_guide
    #
    # @property
    # def parent_last_guide(self):
    #     return self.limb.parent.guides[-1]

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
        guides_grp = self.limb.root.guides_grp
        if guides_grp:
            guides_grp.v.set(True)

        hidden = [grp for grp in (self.limb.root.anim_grp,
                                  self.limb.root.system_grp) if grp]
        for grp in hidden:
            grp.v.set(False)

    def _init_guides_grp(self):
        if not self.limb.root.guides_grp:
            rig_root_grp = self.global_rig_root_grp
            guides_grp = self._create_global_group(
                    'guides', parent=rig_root_grp,
                    pymonk_type=AttributeRegistry.GLOBAL_GUIDE_GRPS)
            self.limb.root.elements.connect.single(guides_grp,
                                               AttributeRegistry.GUIDES_GRP)

    def _init_guide_joints_grp(self):
        if not self.limb.root.guide_joints_grp:
            global_guides_grp = self.limb.root.guides_grp
            guide_joints_grp = self._create_global_group(
                'guide_joints', parent=global_guides_grp,
                pymonk_type=AttributeRegistry.GLOBAL_GUIDE_GRPS)
            self.limb.root.elements.connect.single(
                    guide_joints_grp, AttributeRegistry.GUIDE_JOINTS_GRP)

    def _init_guide_helpers_grp(self):
        if not self.limb.root.guide_helpers_grp:
            guides_grp = self.limb.root.guides_grp
            guide_helpers_grp = self._create_global_group(
                'guide_helpers', parent=guides_grp,
                pymonk_type=AttributeRegistry.GLOBAL_GUIDE_GRPS)
            guide_helpers_grp.overrideEnabled.set(1)
            guide_helpers_grp.overrideDisplayType.set(2)
            self.limb.root.elements.connect.single(guide_helpers_grp,
                                                  AttributeRegistry.GUIDE_HELPERS_GRP)

    def _init_guide_locks_grp(self):
        guide_locks_grp = self.limb.root.guide_locks_grp
        guides_grp = self.limb.root.guides_grp
        if not guide_locks_grp:
            guide_locks_grp = self._create_global_group(
                'guide_locks', parent=guides_grp,
                pymonk_type=AttributeRegistry.GLOBAL_GUIDE_GRPS)
            self.limb.root.elements.connect.single(
                    guide_locks_grp, AttributeRegistry.GUIDE_LOCKS_GRP)

    def _init_global_guide_groups(self):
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
        if self.limb.guides:
            raise ExistingGuidesError(f'Some guides already exist for Limb '
                                      f'{self.limb.unique_label}.')

    @staticmethod
    def _is_tip_guide(item: Transform) -> bool:
        """
        Check the source connections from the limb_part_label attribute and
        verify that it's plugged into a tip_guide attribute.
        Args:
            item: item to verify as a tip_guide.

        Returns: True if connected to a tip_guide attribute.
        """
        connections = pm.listConnections(item.limb_part_label, s=True,
                                         d=False, p=True)
        return connections[0].attrName() == AttributeRegistry.TIP_GUIDE

    @classmethod
    def _set_follower_display(cls, parent_tip_guide: Transform):
        """
        Define given parent_tip_guide as a follower, which means that user
        won't able to directly interact with it.
        Args:
            parent_tip_guide: parent limbs's tip_guide.

        Raises:
            TipGuideError: if parent_tip_guide is not a tip_guide.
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

        Returns:
            Best parent's guide tip_guide if exists, else, last_guide
        """
        LOGGER.info('Getting parent limbs guide...')
        parent = self.limb.parent
        if not parent:
            guides_grp = self.limb.root.guides_grp
            LOGGER.info(f'Returning guides_grp: {guides_grp} because '
                         f'self.parent is: {parent}')
            return guides_grp
        parent_guide = self.limb.parent.base_guide
        LOGGER.info(f'parent_guide: {parent_guide}')
        if parent_guide is None:
            LOGGER.info(f'    parent_guide is None.')
            parent_guide = self.limb.parent.base_guide
            LOGGER.info(f'    parent_guide: {parent_guide}')
        else:
            # if parent has only one child, then set it to follow mode
            LOGGER.info(f'self.parent_pymel_limb.auto_follow.get(): '
                        f'{self.limb.parent.auto_follow})')
            if (len(self.limb.parent.children) == 1 and
                    self.limb.parent.auto_follow):
                parent_tip_guide = self.limb.parent.tip_guide
                try:
                    LOGGER.info(f'Adding parent_pymel_limb follower '
                                f'{self.limb.parent}...')
                    self.limb.elements.add_follower(self.limb.parent)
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

    def _create_guide_node(self, i: int, parent: Transform,
                           radius: float=1.0) -> Transform:
        """
        Create a single guide node and connect it to the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limbs
        has.
        Args:
            i: new guide's index (e.g.: 0 for base guide).
            parent: new guide's parent transform.
            radius: new guide radius value.

        Returns: Newly created guide node's transform.
        """
        if not parent:
            raise MissingGuideParentError(f'Expected a parent guide, for new '
                                          f'{self.limb.model} guide, '
                                          f'got: {parent}.')

        limb_segments = self.limb.segments
        side_override = self._get_side_override(i)
        extra_part = self._get_base_or_split_node_extra_part(i, side_override)
        print(traceback.print_exc())
        name_kwargs = self.limb.naming.name_args.copy()
        name_kwargs['extra_part'] = extra_part
        if side_override:
            name_kwargs['side'] = side_override
        LOGGER.info(f'parent: {parent}')
        guide = create_guide(parent=parent, scale=[1, ] * 3, **name_kwargs)
        guide.radius.set(radius)
        # Connect new guide to limb_loc specific attribute
        self.limb.elements.connect.multi(guide, AttributeRegistry.GUIDES)
        if not i:
            self.limb.elements.connect.single(guide,
                                              AttributeRegistry.BASE_GUIDE)
            self._place_base_guide()
        elif i == limb_segments:
            self.limb.elements.connect.single(guide,
                                              AttributeRegistry.TIP_GUIDE)
        elif i == limb_segments + 1:
            self.limb.elements.connect.single(guide,
                                              AttributeRegistry.UP_GUIDE)

        self._set_guide_color(guide, side=side_override)
        return guide

    def _get_base_or_split_node_extra_part(self, i: int,
                                           side_override: str) -> str:
        """
        Args:
            i:
            side_override:

        Returns: Extra part str based on given i and side_override values.
        """
        limb_segments = self.limb.segments
        half = limb_segments // 2
        if i == 0 and limb_segments == 1:
            return ''
        if i == limb_segments:
            return 'tip'
        elif i == limb_segments + 1:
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
        base_guide = self.limb.guides[0]
        limb_segments = self.limb.segments
        # add 2 for tip and up (if both are True)
        guides_range = limb_segments + tip + up
        for i in range(guides_range):
            parent = base_guide if i else self._get_parent_limb_guide()
            if i >= limb_segments:
                parent = self.limb.base_guide
            if not parent:
                raise MissingGuideParentError(f'Expected a parent guide, for '
                                              f'new {self.limb.model} guide, '
                                              f'got: {parent}.')
            radius = (0.75 if i else 1) * self.scale_ratio
            self._create_guide_node(i, parent, radius=radius)

    def _create_guide_joint(
            self, i: int, parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            pymonk_type=AttributeRegistry.GUIDE_JOINTS) -> Joint:
        """
        Create a joint named after label and side properties.
        Args:
            i: extra string to be added to the name after side and
            parent: optional transform parent (optional)
            matrix: optional matrix so the item is created with a specific
        transformation
            pymonk_type: type of PymelLimb element to be connected
        to. Default is AttributeRegistry.SKIN_JOINTS (optional)

        Returns: Newly created joint node.
        """
        _name_args = dict(self.naming_args)
        try:
            side_override = None
            if self.side_overrides:
                side_override = self.side_overrides[i]
            if side_override:
                _name_args['side'] = side_override
        except IndexError as e:
            LOGGER.warning(str(e))
            side_override = None
        extra_part = self._get_base_or_split_node_extra_part(
            i, side_override=side_override)

        guide_joint = create_base_joint(matrix=matrix, extra_part=extra_part,
                                        parent=parent, **_name_args)

        self.limb.elements.connect.multi(guide_joint, pymonk_type)
        return guide_joint

    def _constrain_pymel_limb(self):
        LOGGER.info('Constraint PymelLimb...')
        # matrix_constraint(self.base_guide, self.pymel_limbs)
        pm.parentConstraint(self.limb.elements.base_guide, self.limb.model)

    def _get_guide_type(self, guide: Transform) -> str:
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        Args:
            guide: guide transform

        Returns:
            Color name.
        """
        if not guide:
            raise ValueError(f'Expected a guide, got: {guide}')

        if guide == self.limb.base_guide:
            return GuideTypes.BASE
        try:
            if guide == self.limb.tip_guide:
                return GuideTypes.TIP
        except MissingLimbModelAttributeError as e:
            LOGGER.debug(str(e))
        try:
            if guide == self.limb.up_guide:
                return GuideTypes.UP
        except MissingLimbModelAttributeError as e:
            LOGGER.debug(str(e))
        return GuideTypes.SPLIT

    @abstractmethod
    def _create_guide_joints(self):
        pass

    def _get_guide_color_from_type(self, guide_type: str) -> str:
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        Args:
            guide_type: guide type name (base, split, up or tip)

        Returns:
            Color name.
        """
        guide_colors = {GuideTypes.BASE: self.GuideColors.BASE,
                        GuideTypes.TIP: self.GuideColors.TIP,
                        GuideTypes.UP: self.GuideColors.UP,
                        GuideTypes.SPLIT: self.GuideColors.SPLIT}
        return guide_colors.get(guide_type)

    def _get_guide_color_from_side(self, guide_side: str) -> str:
        """
        Get a guide color based on guide's function in the guide hierarchy
        (base, tip, up or split)
        Args:
            guide_side: guide side name

        Returns:
            Color name.
        """
        guide_colors = {self.GuideSides.CENTER: self.GuideColors.BASE,
                        self.GuideSides.LEFT: self.GuideColors.LEFT,
                        self.GuideSides.RIGHT: self.GuideColors.RIGHT}
        return guide_colors.get(guide_side)

    def _get_guide_shader(self, guide_type: str) -> ShadingEngine:
        """
        Get a guide shader base on guide_type.
        Args:
            guide_type: guide type name (base, split, up or tip)

        Returns:
            Guide shader.
        """
        guide_shaders = {GuideTypes.BASE: self.base_guides_shader,
                         GuideTypes.TIP: self.tip_guides_shader,
                         GuideTypes.UP: self.up_guides_shader,
                         GuideTypes.SPLIT: self.split_guides_shader,
                         self.GuideSides.CENTER: self.base_guides_shader,
                         self.GuideSides.RIGHT: self.up_guides_shader,
                         self.GuideSides.LEFT: self.split_guides_shader}
        return guide_shaders.get(guide_type)

    def _set_guide_color_from_type(self, guide):
        guide_type = self._get_guide_type(guide)
        color = self._get_guide_color_from_type(guide_type)
        shader = self._get_guide_shader(guide_type)
        set_color(guide, color=color)
        assign_lambert(guide, shader, use_existing=True)

    def _set_color_from_side(self, guide, side):
        color = self._get_guide_color_from_side(side)
        shader = self._get_guide_shader(side)

        set_color(guide, color=color)
        assign_lambert(guide, shader, use_existing=True)

    def _set_guide_color(self, guide, side=None):
        """
        Assign both a wireframe (shape) color and a shader to the given guide.
        On three sides limbs a side should be provided.
        Args:
            guide:
            side: this argument is mandatory on three sides limbs such as the
            Mouth.

        Returns:

        """
        limb_sides = self.limb.limb_sides
        if limb_sides == 1:
            # use type to color guides on single sided limbs
            self._set_guide_color_from_type(guide)
        elif limb_sides == 3:
            # use side to color guides on three sided limbs
            self._set_color_from_side(guide, side=side)
        else:
            raise NotImplementedError(f'Expected a limb with either 1 or 3 '
                                      f'sides, got: {limb_sides}.')

    def _place_base_guide(self):
        """
        Place base guide.
        """
        pm.xform(self.limb.base_guide, ws=True, t=self.base_position)

    def _get_node_position(self, start_position, direction_vector):
        LOGGER.info(f'start_position: {start_position}')
        LOGGER.info(f'direction_vector: {direction_vector}')
        length = self.limb.attribute.length
        LOGGER.info(f'length: {length}')
        end_position = get_end_position(start_position, direction_vector,
                                        length)
        return end_position

    def _place_tip_and_up_guides(self):
        """
        Place tip and up guides.
        """
        base_p = self.base_position
        for guide, direc in (
                (self.limb.tip_guide, self.limb.attribute.direction),
                (self.limb.up_guide, self.limb.attribute.up_direction)):
            pm.xform(guide, ws=True, t=self._get_node_position(base_p, direc))

    def _check_distance_between_guides(self, check_tol=0.0001):
        """
        # TMP DEBUG - check distance between base and tip
        """
        base_guide = self.limb.base_guide
        tip_guide = self.limb.tip_guide
        up_guide = self.limb.up_guide
        length = self.limb.attribute.length
        pymel_limb = self.limb.attribute.model
        for guide, label in ((tip_guide, 'tip'), (up_guide, 'up')):
            if guide:
                distance = get_distance_between_items(base_guide, guide)
                if not is_close(distance, length, rel_tol=check_tol):
                    raise ValueError(f'Expected a distance of length {length} '
                                     f'between {pymel_limb} base and {label} '
                                     f'guide, got {distance}.')

    def _create_arc_length_dimension_node(self,
                                          curve_transform: Transform,
                                          curve_shape: NurbsCurve,
                                          i: int) -> ArcLengthDimension:
        """
        Create an arcLengthDimension node to evaluate the distance between
        curve start and specific vertex i.
        Args:
            curve_transform:
            curve_shape: nurbsCurve shape
            i: vertex index (U parameter)

        Returns:
            Arc length dimension node
        """
        arc_length = self._create_node(
            MayaNodeType.ARC_LENGTH_DIMENSION, extra_part=f'{i}',
            parent=curve_transform,
            pymonk_type=AttributeRegistry.GUIDE_SYSTEM_NODES)
        arc_length.uParamValue.set(i)
        pm.connectAttr(curve_shape.worldSpace[0], arc_length.nurbsGeometry)
        arc_length.v.set(False)
        return arc_length

    def _create_curve(self, *args,
                      pymonk_type=AttributeRegistry.GUIDE_SYSTEM_NODES,
                      **kwargs):
        return super()._create_curve(*args, pymonk_type=pymonk_type, **kwargs)

    def _create_curve_from_guides(self, guides: List[Transform]) -> Transform:
        """
        Args:
            guides: set of guides

        Returns: guide curve.
        """
        curve_kwargs = get_curve_dict_from_transforms(list(guides))
        nurbs_curve = self._create_curve(name='guide', periodic=self.periodic,
                                         **curve_kwargs)
        curve_shape = nurbs_curve.getShape(type=MayaShape.NURBS_CURVE)
        # connect nurbs point with guide world space position
        arc_length_nodes = []
        for i, guide in enumerate(guides):
            locator_shapes = guide.getShapes(type=MayaShape.LOCATOR)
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
                    MayaNodeType.MULTIPLY_DIVIDE, extra_part=extra_part,
                    pymonk_type=AttributeRegistry.GUIDE_SYSTEM_NODES)
                md.operation.set(2)
                guide = guides[i + 1]
                length_ratio_attr = add_attr(guide, MayaAttributeType.DOUBLE,
                                             ln='length_ratio')
                mdl = self._create_node(
                        MayaNodeType.MULT_DOUBLE_LINEAR,
                        extra_part=extra_part,
                        pymonk_type=AttributeRegistry.GUIDE_SYSTEM_NODES)
                pm.connectAttr(arc_length_node.arcLength, md.input1X)
                pm.connectAttr(total_length.arcLength, md.input2X)
                pm.connectAttr(md.outputX, mdl.input1)
                mdl.input2.set(100)
                pm.connectAttr(mdl.output, length_ratio_attr)

        pm.parent(nurbs_curve, self.limb.root.guide_helpers_grp)

        return nurbs_curve

    def _create_guide_curve(self) -> Transform:
        """
        Create a nurbs curve with as many points as there are guides in guides.
        Returns:
            NurbsCurve transform
        Raises:
            LimbLengthError: if self.limb_segments is not at least equals 2
        """
        guides = self.limb.guides
        if len(guides) < 2:
            raise SegmentsError('Guide curve can only be created on limbs '
                                'guide with 2 or more nodes.')
        # define the set of guides (depending on periodic mode)
        guides = guides if self.periodic else guides[:-1]

        if len(guides) < 3 and self.periodic:
            raise SegmentsError(f'Expected at least 3 guides to create '
                                f'periodic curve, got {len(guides)}.')

        # create nurbs curve with 1 point for each guide
        return self._create_curve_from_guides(guides)

    def _create_plane(self, side: str=None,
                      extra_part: str='guide') -> Transform:
        base_guide = self.limb.base_guide
        tip_guide = self.limb.tip_guide
        up_guide = self.limb.up_guide
        vertices = self.plane_vertices
        if not base_guide:
            raise BaseGuideError(f'Expected a base_guide, got: {base_guide}.')
        if not tip_guide:
            raise TipGuideError(f'Expected a tip_guide, got: {tip_guide}.')
        if not up_guide:
            raise UpGuideError(f'Expected an up_guide, got {up_guide}.')

        unique_label = self.limb.unique_label
        core_name = unique_label
        # force xform output into a tuple to be able to run set in the entire
        # list afterward

        plane_points = [(0, 0, 0), ] * vertices
        plane_name = self.limb.naming_convention.get_name(
            core_name, RiggingNodeType.SYSTEM_MSH, side=side,
            extra_part=extra_part)

        poly_plane, poly_create_node = pm.polyCreateFacet(n=plane_name,
                                                          p=plane_points)
        poly_plane = pm.PyNode(poly_plane)
        poly_shape = poly_plane.getShape(type=MayaNodeType.MESH)
        if vertices == 3:
            for i, guide in enumerate([self.limb.base_guide,
                                       self.limb.tip_guide,
                                       self.limb.up_guide]):
                locator_shape = guide.getShape(type=MayaNodeType.LOCATOR)
                pm.connectAttr(locator_shape.worldPosition[0],
                               poly_shape.pnts[i])
        elif vertices == 4:
            settings = ((None, None, None),
                        (-1, -1, None),
                        (-1, -1, 1),
                        (1, 1, 1))
            for i, factors in enumerate(settings):
                if i == 0:
                    locator_shape = self.limb.up_guide.getShape(
                        type=MayaNodeType.LOCATOR)
                    pm.connectAttr(locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                else:
                    extra_part = f'{extra_part}square_corner{i}'
                    square_locator = create_locator(
                        core_name=unique_label,
                        side=self.limb.attribute.side,
                        parent=self.limb.base_guide,
                        naming_convention=self.limb.naming_convention,
                        extra_part=extra_part)
                    square_locator_shape = square_locator.getShape()
                    pm.connectAttr(square_locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                    md_type = MayaNodeType.MULTIPLY_DIVIDE
                    square_md = pm.createNode(
                        md_type, n=self.limb.naming_convention.get_name(
                            core_name=self.limb.unique_label,
                            item_type=md_type,
                            side=self.limb.attribute.side,
                            extra_part=extra_part)
                    )
                    pm.connectAttr(self.limb.up_guide.tx, square_md.input1X)
                    pm.connectAttr(self.limb.up_guide.ty, square_md.input1Y)
                    if factors[2] is None:
                        pm.connectAttr(self.limb.up_guide.tz,
                                       square_md.input1Z)
                        square_md.input2.set(factors[0], factors[1], 1)
                    else:
                        pm.connectAttr(self.limb.tip_guide.tz,
                                       square_md.input1Z)
                        square_md.input2.set(*factors)
                    pm.connectAttr(square_md.output, square_locator.t)
                    self.limb.elements.connect.multi(
                            square_locator,
                            AttributeRegistry.GUIDE_SYSTEM_NODES)
        else:
            raise ValueError(f'Expected 3 or 4 vertices, got: {vertices}.')

        lambert_shader = assign_lambert(
            [poly_plane, ], self.GUIDE_SHADER_NAME, use_existing=True)
        lambert_shader.transparency.set(self.GUIDE_SHADER_ALPHA)
        lambert_shader.incandescence.set(self.GUIDE_SHADER_INCANDESCENCE)
        pm.parent(poly_plane, self.limb.root.guide_helpers_grp)
        self.limb.elements.connect.multi(
                poly_plane, AttributeRegistry.GUIDE_SYSTEM_NODES)

        return poly_plane

    def post_create(self):
        LOGGER.info('post_create...')
        # restore leader connections
        leader = self.limb.leader
        if leader and self.limb.tip_guide:
            new_best_parent = self.limb.base_guide
            pm.parent(self.limb.tip_guide, new_best_parent)
            pm.parentConstraint(leader.model, self.limb.tip_guide)
            if leader.guides:
                self._set_follower_display(self.limb.tip_guide)
                # parent leader_base_guide to follower_base_guide
                pm.parent(leader.base_guide, new_best_parent)

        # restore follower connections
        try:
            followers = self.limb.followers
            if followers:
                for follower in followers:
                    follower_tip_guide = follower.tip_guide
                    pm.parentConstraint(self.limb.model, follower_tip_guide)
                    # matrix_constraint(self.pymel_limbs, follower_tip_guide)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))

        self.limb.root.model.v.set(0)

    def delete_memory_locs(self):
        try:
            self.delete_limb_elements(AttributeRegistry.GUIDES_MEMORY)
        except (MissingLimbModelAttributeError,
                LimbModelMultiAttributeError) as e:
            LOGGER.warning(str(e))

    def set_guides_mode(self):
        """Show Guides and Hide limbs, system and anim groups."""
        hide_items(self.limb.root.limbs_grp,
                         self.limb.root.system_grp,
                         self.limb.root.anim_grp)
        show_items(self.limb.root.guides_grp, self.limb.root.base_guide)
