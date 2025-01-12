from abc import abstractmethod
from typing import List, Optional

import pymel.core as pm
from pymel.core.nodetypes import (Transform, Joint, ArcLengthDimension,
                                  NurbsCurve, ShadingEngine)

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.display import set_color
from smks_core.maya.create.guide import create_guide
from smks_core.maya.create.locator import create_locator
from smks_core.maya.shaders import assign_lambert
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.maya.nodes.xforms.pymel import (get_distance_between_items,
                                               create_base_joint)

from smks_core.maya.rigging.script_curve import get_curve_dict_from_transforms

from smks_core.pymonk.maya.builders.maya_builder import MayaBuilder
from smks_core.pymonk.enums.guides_enum import GuideType
from smks_core.pymonk.exceptions.builders import SegmentsError
from smks_core.pymonk.exceptions.limbs.guides import (ExistingGuidesError,
                                                      BaseGuideError,
                                                      TipGuideError,
                                                      UpGuideError,
                                                      MissingGuideParentError)
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError, LimbModelMultiAttributeError)
from smks_core.pymonk.maya.builders.builder_tools import (
    create_guide_shader, get_guide_color_from_type, get_guide_color_from_side,
    set_follower_display)
from smks_core.pymonk.maya.builders.enums import GuideSides, GuideColors
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.limb_tools import get_limb_followers
from smks_core.pymonk.maya.limb_hierarchy_tools import get_children_limbs
from smks_core.pymonk.maya.root_limb_attributes import RootLimbAttribute

from smks_core.python.math_tools import is_close, get_end_position


class _GuideMayaBuilder(MayaBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.FOLLOWERS,
                                      RootLimbAttribute.GLOBAL_GUIDE_GRPS,
                                      LimbAttribute.GUIDES_GRP,
                                      LimbAttribute.GUIDE_JOINTS_GRP,
                                      LimbAttribute.GUIDES,
                                      LimbAttribute.GUIDE_JOINTS,
                                      LimbAttribute.GUIDE_HELPERS_GRP,
                                      LimbAttribute.GUIDE_LOCKS_GRP,
                                      LimbAttribute.GUIDE_SYSTEM_NODES})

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

    @property
    def base_guides_shader(self):
        if self._base_guides_shader is None:
            self._base_guides_shader = create_guide_shader('base',
                                                           GuideColors.BASE)
        return self._base_guides_shader

    @property
    def split_guides_shader(self):
        if self._split_guides_shader is None:
            self._split_guides_shader = create_guide_shader('split',
                                                            GuideColors.SPLIT)
        return self._split_guides_shader

    @property
    def tip_guides_shader(self):
        if self._tip_guides_shader is None:
            self._tip_guides_shader = create_guide_shader('tip',
                                                          GuideColors.TIP)
        return self._tip_guides_shader

    @property
    def up_guides_shader(self):
        if self._up_guides_shader is None:
            self._up_guides_shader = create_guide_shader('up', GuideColors.UP)
        return self._up_guides_shader

    def _set_guides_display_mode(self):
        guides_grp = self.root.guides_grp
        if guides_grp:
            guides_grp.v.set(True)

        hidden = [grp for grp in (self.root.anim_grp,
                                  self.root.system_grp) if grp]
        for grp in hidden:
            grp.v.set(False)

    def _check_existing_guides(self):
        """
        Raises:
            ExistingGuidesError: if some guides already exist for Limb.
        """
        if self.limb.guides:
            raise ExistingGuidesError(f'Some guides already exist for Limb '
                                      f'{self.unique_label}.')

    def get_parent_limb_guide(self) -> Transform:
        """
        Returns:
            Best parent's guide tip_guide if exists, else, last_guide
        """
        limb = self.limb
        parent = self.parent
        if not parent:
            return self.root.guides_grp

        parent_guide = parent.base_guide
        if parent_guide:
            # if parent has only one child, then set it to follow mode
            children = get_children_limbs(parent)
            if (len(children) == 1 and
                    parent.auto_follow):
                parent_tip_guide = parent.tip_guide
                followers = get_limb_followers(limb)
                LOGGER.info(f'Checking if parent: {parent} is already in '
                            f'{limb}\'s followers: {followers}')
                if not parent in followers:
                    LOGGER.info(f'Adding parent: {parent} as a follower of '
                                f'{limb}.')
                    limb.add_follower(parent)
                set_follower_display(parent_tip_guide)
        return parent_guide

    def _get_side_override(self, i: int) -> Optional[str]:
        """
        Get side override base on guide index i
        Args:
            i: guide index (position of the guide in the creation)

        Returns:
            either a side name, or None
        """
        side_overrides = self.side_overrides
        try:
            return side_overrides[i] if side_overrides else None
        except IndexError as e:
            LOGGER.warning(str(e))
            return None

    def _connect_guide(self, guide: Transform, i: int):
        """
        Connect new guide to limb_loc specific attribute
        Args:
            guide:
            i:
        """
        limb_segments = self.limb.segments

        self.connect_multi(guide, LimbAttribute.GUIDES)
        if not i:
            self.connect_single(guide, LimbAttribute.BASE_GUIDE)
            self._place_base_guide()
        elif i == limb_segments:
            self.connect_single(guide, LimbAttribute.TIP_GUIDE)
        elif i == limb_segments + 1:
            self.connect_single(guide, LimbAttribute.UP_GUIDE)

    def _check_guide_parent_exists(self, parent):
        """
        Check if parent is not empty.
        Args:
            parent:

        Raises:
            MissingGuideParentError: if parent is empty.
        """
        if not parent:
            raise MissingGuideParentError(f'Expected a parent guide, for new '
                                          f'{self.limb.model} guide, '
                                          f'got: {parent}.')

    @property
    def _create_guide_function(self):
        return create_guide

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
        self._check_guide_parent_exists(parent)

        side_override = self._get_side_override(i)

        self.naming.extra_part = self._get_base_or_split_node_extra_part(
                i, side_override)
        if side_override:
            self.naming.side = side_override

        LOGGER.info('Creating guide')
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'self.naming.side: {self.naming.side}')
        guide = self._create_guide_function(core_name=self.naming.core_name,
                             side=self.naming.side,
                             extra_part=self.naming.extra_part,
                             parent=parent)
        guide.radius.set(radius)

        self._connect_guide(guide, i)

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
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'self.naming.side: {self.naming.side}')
        tip = self.tip
        up = self.up
        limb_segments = self.limb.segments
        # add 2 for tip and up (if both are True)
        guides_range = limb_segments + tip + up
        for i in range(guides_range):
            parent = self.limb.guides[0] if i else self.get_parent_limb_guide()
            if i >= limb_segments:
                parent = self.limb.base_guide
            if not parent:
                raise MissingGuideParentError(f'Expected a parent guide, for '
                                              f'new {self.limb.model} guide, '
                                              f'got: {parent}.')
            radius = (0.75 if i else 1) * self.scale_ratio
            self._create_guide_node(i, parent, radius=radius)

    def _create_guide_joint(self, i: int, parent: Transform=None,
                            matrix: List[float]=MAYA_IDENTITY,
                            pymonk_type=LimbAttribute.GUIDE_JOINTS) -> Joint:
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
        try:
            side_override = None
            if self.side_overrides:
                side_override = self.side_overrides[i]
            if side_override:
                self.naming.side = side_override
        except IndexError as e:
            LOGGER.warning(str(e))
            side_override = None
        extra_part = self._get_base_or_split_node_extra_part(i, side_override)

        guide_joint = create_base_joint(core_name=self.naming.core_name,
                                        matrix=matrix, extra_part=extra_part,
                                        parent=parent, side=self.naming.side)

        self.connect_multi(guide_joint, pymonk_type)
        return guide_joint

    def _constrain_limb_model(self):
        base_guide = self.limb.base_guide
        model = self.limb.model
        LOGGER.info(f'Constraining model {model} with base_guide {base_guide} '
                    f'using parentConstraint...')
        # matrix_constraint(self.base_guide, self.pymel_limbs)
        pm.parentConstraint(self.limb.base_guide, self.limb.model)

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
            return GuideType.BASE
        try:
            if guide == self.limb.tip_guide:
                return GuideType.TIP
        except MissingLimbModelAttributeError as e:
            LOGGER.debug(str(e))
        try:
            if guide == self.limb.up_guide:
                return GuideType.UP
        except MissingLimbModelAttributeError as e:
            LOGGER.debug(str(e))
        return GuideType.SPLIT

    @abstractmethod
    def _create_guide_joints(self):
        pass

    def _get_guide_shader(self, guide_type: str) -> ShadingEngine:
        """
        Get a guide shader base on guide_type.
        Args:
            guide_type: guide type name (base, split, up or tip)

        Returns:
            Guide shader.
        """
        guide_shaders = {GuideType.BASE   : self.base_guides_shader,
                         GuideType.TIP    : self.tip_guides_shader,
                         GuideType.UP     : self.up_guides_shader,
                         GuideType.SPLIT  : self.split_guides_shader,
                         GuideSides.CENTER: self.base_guides_shader,
                         GuideSides.RIGHT : self.up_guides_shader,
                         GuideSides.LEFT  : self.split_guides_shader}
        return guide_shaders.get(guide_type)

    def _set_guide_color_from_type(self, guide):
        guide_type = self._get_guide_type(guide)
        color = get_guide_color_from_type(guide_type)
        shader = self._get_guide_shader(guide_type)
        set_color(guide, color=color)
        assign_lambert(guide, shader, use_existing=True)

    def _set_color_from_side(self, guide, side):
        color = get_guide_color_from_side(side)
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
        length = self.limb.length
        end_position = get_end_position(start_position, direction_vector,
                                        length)
        return end_position

    def _place_tip_and_up_guides(self):
        """
        Place tip and up guides.
        """
        base_p = self.base_position
        for guide, direc in ((self.limb.tip_guide, self.limb.direction),
                             (self.limb.up_guide, self.limb.up_direction)):
            pm.xform(guide, ws=True, t=self._get_node_position(base_p, direc))

    def _check_distance_between_guides(self, check_tol=0.0001):
        """
        # TMP DEBUG - check distance between base and tip
        """
        base_guide = self.limb.base_guide
        tip_guide = self.limb.tip_guide
        up_guide = self.limb.up_guide
        length = self.limb.length
        pymel_limb = self.limb.model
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
            pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
        arc_length.uParamValue.set(i)
        pm.connectAttr(curve_shape.worldSpace[0], arc_length.nurbsGeometry)
        arc_length.v.set(False)
        return arc_length

    def _create_curve(self, *args,
                      pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES,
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
                    pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
                md.operation.set(2)
                guide = guides[i + 1]
                length_ratio_attr = add_attr(guide, MayaAttributeType.DOUBLE,
                                             ln='length_ratio')
                mdl = self._create_node(
                        MayaNodeType.MULT_DOUBLE_LINEAR,
                        extra_part=extra_part,
                        pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
                pm.connectAttr(arc_length_node.arcLength, md.input1X)
                pm.connectAttr(total_length.arcLength, md.input2X)
                pm.connectAttr(md.outputX, mdl.input1)
                mdl.input2.set(100)
                pm.connectAttr(mdl.output, length_ratio_attr)

        pm.parent(nurbs_curve, self.root.guide_helpers_grp)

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

        # force xform output into a tuple to be able to run set in the entire
        # list afterward

        plane_points = [(0, 0, 0), ] * vertices
        plane_name = self.get_name(RiggingNodeType.SYSTEM_MSH,
                                   core_name=self.unique_label,
                                   side=side,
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
                        core_name=self.unique_label,
                        side=self.limb.side,
                        parent=self.limb.base_guide,
                        naming_convention=self.naming_convention,
                        extra_part=extra_part)
                    square_locator_shape = square_locator.getShape()
                    pm.connectAttr(square_locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                    md_type = MayaNodeType.MULTIPLY_DIVIDE
                    name = self.limb.naming_convention.get_name(
                                    self.limb.unique_label, md_type,
                                    side=self.limb.side, extra_part=extra_part)
                    square_md = pm.createNode(md_type, n=name)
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
                    self.connect_multi(
                            square_locator,
                            LimbAttribute.GUIDE_SYSTEM_NODES)
        else:
            raise ValueError(f'Expected 3 or 4 vertices, got: {vertices}.')

        lambert_shader = assign_lambert(
            [poly_plane, ], self.GUIDE_SHADER_NAME, use_existing=True)
        lambert_shader.transparency.set(self.GUIDE_SHADER_ALPHA)
        lambert_shader.incandescence.set(self.GUIDE_SHADER_INCANDESCENCE)
        pm.parent(poly_plane, self.root.guide_helpers_grp)
        self.connect_multi(
                poly_plane, LimbAttribute.GUIDE_SYSTEM_NODES)

        return poly_plane

    def post_create(self):
        LOGGER.info('post_create...')
        # restore leader connections
        leader = self.leader
        if leader and self.limb.tip_guide:
            new_best_parent = self.limb.base_guide
            pm.parent(self.limb.tip_guide, new_best_parent)
            pm.parentConstraint(leader.model, self.limb.tip_guide)
            if leader.guides:
                set_follower_display(self.limb.tip_guide)
                # parent leader_base_guide to follower_base_guide
                pm.parent(leader.base_guide, new_best_parent)

        # restore follower connections
        try:
            for follower in self.followers:
                follower_tip_guide = follower.tip_guide
                pm.parentConstraint(self.limb.model, follower_tip_guide)
                # matrix_constraint(self.pymel_limbs, follower_tip_guide)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))

        self.root.model.v.set(0)

    def delete_memory_locs(self):
        try:
            self.limb.elements.delete(LimbAttribute.GUIDES_MEMORY)
        except (MissingLimbModelAttributeError,
                LimbModelMultiAttributeError) as e:
            LOGGER.warning(str(e))
