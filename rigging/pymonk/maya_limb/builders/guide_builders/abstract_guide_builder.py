from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.python.math_tools import is_close

from smks_core.utils.maya import XFORM_ATTRIBUTES
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.attributes import lock_attributes
from smks_core.utils.maya.display import get_rgb_code_from_name
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.shaders import assign_lambert
from smks_core.utils.maya.shaders import create_shader
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.maya.xforms import get_distance_between_items
from smks_core.utils.maya.xforms import get_end_position

from smks_core.rigging import create
from smks_core.rigging.elements import RigElements
from smks_core.rigging.script_curve import get_curve_dict_from_transforms

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.builders.abstract_builder import\
    AbstractBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError, FollowerError, TipGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuideParentError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    SegmentsError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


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
        self.periodic = False
        self.GUIDE_SHADER_NAME = 'guides_lambert'
        self.GUIDE_SHADER_ALPHA = (.922078,) * 3
        self.GUIDE_SHADER_INCANDESCENCE = (0.0324675, 0.0112143, 0)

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

    @property
    def fly_controller(self):
        return self.root.get_anims()[-1]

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

    def _set_guides_display_mode(self):
        visible = []
        try:
            visible.append(self.global_guides_root_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
        for grp in visible:
            grp.v.set(True)

        hidden = []
        try:
            hidden.append(self.global_anim_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
        try:
            hidden.append(self.global_msh_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
        try:
            hidden.append(self.global_system_grp)
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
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

    def _pre_create(self):
        """
        Check if some guides connected to limb_loc already exist
        :return:
        :rtype:
        :raises:
            ExistingGuidesError: if some guides already exist for Limb.
        """
        if self.pymel_limb.get_guides():
            raise ExistingGuidesError(f'Some guides already exist for Limb'
                                      f' {self.limb_name}.')

    @staticmethod
    def _set_follower_display(parent_tip_guide):
        """
        Define given parent_tip_guide as a follower, which means that user
        won't able to directly interact with it.
        :param parent_tip_guide:
        :type parent_tip_guide:
        """
        if not hasattr(parent_tip_guide, 'tip'):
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
        :rtype: Pymel instance of parent limb guide node
        """
        if not self.parent_pymel_limb:
            return None
        parent_guide = self.parent_base_guide
        if parent_guide is None:
            parent_guide = self.parent_base_guide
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

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it to the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        if not parent:
            raise MissingGuideParentError(f'Expected a parent, got {parent}.')
        name_kwargs = self.name_args.copy()
        name_kwargs['extra_part'] = extra_part
        guide = create.guide(
            parent=parent,
            scale=[1, ] * 3,
            **name_kwargs
        )
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        parent = self.guides[0] if i else self._get_parent_limb_guide()
        extra_part = str(i + 1) if self.limb_segments > 1 else ''
        self._create_guide_node(extra_part=extra_part, parent=parent)

    def _create_base_and_split_guides(self, limb_segments):
        for i in range(limb_segments):
            self._create_base_or_split_node(i)

    def _constrain_pymel_limb(self):
        # matrix_constraint(self.base_guide, self.pymel_limb)
        pm.parentConstraint(self.base_guide, self.pymel_limb)

    def _create_tip_guide(self, base_guide):
        """
        Create a tip guide node
        """
        LOGGER.info(f'Creating tip guide for pymel_limb {self.pymel_limb}...')
        guide = self._create_guide_node(extra_part='tip',
                                        parent=base_guide)
        guide.addAttr('tip', at='bool')
        LOGGER.info(f'tip_guide: {guide}')
        return guide

    def _create_up_guide(self, base_guide):
        """
        Create an up guide node
        """
        guide = self._create_guide_node(extra_part='up', parent=base_guide)
        guide.addAttr('up', at='bool')
        return guide

    def _create_tip_and_up_guides(self, base_guide):
        LOGGER.info(f'Creating tip and up guides for pymel_limb '
                    f'{self.pymel_limb}...')
        tip_guide = self._create_tip_guide(base_guide)
        up_guide = self._create_up_guide(base_guide)
        return tip_guide, up_guide

    def _get_guide_color(self, guide):
        if guide == self.base_guide:
            return self.GuideColors.BASE
        elif guide == self.tip_guide:
            return self.GuideColors.TIP
        elif guide == self.up_guide:
            return self.GuideColors.UP
        else:
            return self.GuideColors.SPLIT

    def _get_guide_shader(self, guide):
        if guide == self.base_guide:
            return self.base_guides_shader
        elif guide == self.tip_guide:
            return self.tip_guides_shader
        elif guide == self.up_guide:
            return self.up_guides_shader
        else:
            return self.split_guides_shader

    def _set_guide_color(self, guide):
        set_color(guide, color=self._get_guide_color(guide))
        assign_lambert(guide, self._get_guide_shader(guide), use_existing=True)

    def _set_guides_color(self):
        """
        Set color for each guide node, based on their position in the limb
        """
        self._set_guide_color(self.base_guide)
        self._set_guide_color(self.tip_guide)
        self._set_guide_color(self.up_guide)
        for split_guide in self.split_guides:
            self._set_guide_color(split_guide)

    def _place_base_guide(self):
        """
        Place base guide.
        """
        pm.xform(self.base_guide, ws=True, t=self.base_position)

    def _get_node_position(self, start_position, direction_vector):
        LOGGER.info('Getting node position...')
        LOGGER.info(f'start_position: {start_position}')
        LOGGER.info(f'direction_vector: {direction_vector}')
        end_position = get_end_position(
            start_position, direction_vector, self.length)
        LOGGER.info(f'end_position: {end_position}')
        return end_position

    def _place_tip_and_up_guides(self):
        """
        Place tip and up guides.
        """
        base_p = self.base_position
        for guide, direc in ((self.tip_guide, self.direction),
                             (self.up_guide, self.up_direction)):
            pm.xform(guide, ws=True, t=self._get_node_position(base_p, direc))

    @staticmethod
    def _check_distance_between_guides(base_guide, tip_guide, up_guide,
                                       length, pymel_limb, check_tol=0.0001):
        """
        # TMP DEBUG - check distance between base and tip
        """
        for guide, label in ((tip_guide, 'tip'), (up_guide, 'up')):
            distance = get_distance_between_items(base_guide, guide)
            if not is_close(distance, length, rel_tol=check_tol):
                raise ValueError(f'Expected a distance of length {length} '
                                 f'between {pymel_limb} base and {label} guide,'
                                 f' got {distance}.')

    def _create_arc_length_dimension_node(
            self, curve_transform, curve_shape, i):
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
        LOGGER.info(f'Creating arcLengthDimension {i}...')
        LOGGER.info(f'curve_transform {curve_transform}')
        LOGGER.info(f'curve_shape {curve_shape}')
        arc_length = self._create_node(
            'arcLengthDimension', extra_part=f'{i}', parent=curve_transform,
            pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
        arc_length.uParamValue.set(i)
        pm.connectAttr(curve_shape.worldSpace[0], arc_length.nurbsGeometry)
        arc_length.v.set(False)
        return arc_length

    def _create_curve(self, *args,
                      pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES, **kwargs):
        return super(AbstractGuideBuilder, self)._create_curve(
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
                    'multiplyDivide', extra_part=extra_part,
                    pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
                md.operation.set(2)
                guide = guides[i + 1]
                length_ratio_attr = add_attr(guide, 'double', ln='length_ratio')
                mdl = self._create_node(
                    'multDoubleLinear', extra_part=extra_part,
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
        if len(self.guides) < 2:
            raise SegmentsError('Guide curve can only be created on limb '
                                'guide with 2 or more nodes.')
        # define the set of guides (depending on periodic mode)
        guides = self.guides if self.periodic else self.guides[:-1]

        if len(guides) < 3 and self.periodic:
            raise SegmentsError(f'Expected at least 3 guides to create '
                                f'periodic curve, got {len(guides)}.')

        # create nurbs curve with 1 point for each guide
        self._create_curve_from_guides(guides=guides)

    def _create_plane(self, side=None, extra_part='', vertices=3):
        core_name = self.pymel_limb.label
        # force xform output into a tuple to be able to run set in the entire
        # list afterwards

        plane_points = [(0, 0, 0), ] * vertices
        plane_name = self.naming_convention.get_name(
            core_name, 'system_mesh', side=side, extra_part=extra_part)

        poly_plane, poly_create_node = pm.polyCreateFacet(
            n=plane_name, p=plane_points)
        poly_plane = pm.PyNode(poly_plane)
        poly_create_node = pm.PyNode(poly_create_node)
        poly_shape = poly_plane.getShape(type='mesh')
        if vertices == 3:
            for i, guide in enumerate(
                    [self.base_guide, self.tip_guide, self.up_guide]):
                locator_shape = guide.getShape(type='locator')
                pm.connectAttr(locator_shape.worldPosition[0],
                               poly_shape.pnts[i])
        elif vertices == 4:
            settings = (
                (None, None, None),
                (-1, -1, None),
                (-1, -1, 1),
                (1, 1, 1)
            )
            for i, factors in enumerate(settings):
                if i == 0:
                    locator_shape = self.up_guide.getShape(type='locator')
                    pm.connectAttr(locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                else:
                    extra_part = f'{extra_part}square_corner{i}'
                    square_locator = create.locator(
                        core_name=self.limb_name,
                        side=self.side_name,
                        parent=self.base_guide,
                        naming_convention=self.naming_convention,
                        extra_part=extra_part)
                    square_locator_shape = square_locator.getShape()
                    pm.connectAttr(square_locator_shape.worldPosition[0],
                                   poly_shape.pnts[i])
                    md_type = 'multiplyDivide'
                    square_md = pm.createNode(
                        md_type, n=self.naming_convention.get_name(
                            core_name=self.limb_name,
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

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        pymel_limb = self.pymel_limb
        length = self.length
        limb_segments = self.limb_segments

        self._create_base_and_split_guides(limb_segments)
        base_guide = self.base_guide

        self._constrain_pymel_limb()

        self._create_tip_and_up_guides(base_guide)
        # if self.limb_type != PymonkEnum.FOOT:
        #     self._create_reverse_foot_guides(
        self._set_guides_color()
        self._place_base_guide()

        guides = self.guides
        base_guide = self.base_guide

        if not len(guides) > 1:
            return

        self._place_tip_and_up_guides()

        splits = self.split_guides
        tip_guide = self.tip_guide
        up_guide = self.up_guide

        self._check_distance_between_guides(base_guide, tip_guide, up_guide,
                                            length, pymel_limb)

    @abstractmethod
    def build(self):
        pass

    def post_create(self):
        # restore leader connections
        leader_pymel_limb = self.pymel_limb.get_leader()
        if leader_pymel_limb and self.tip_guide:
            LOGGER.info(f'{self.pymel_limb} has a leader: {leader_pymel_limb}.')
            new_best_parent = self.base_guide
            pm.parent(self.tip_guide, new_best_parent)
            LOGGER.info(f'Adding parent constraint from {leader_pymel_limb} to '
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
                LOGGER.info(f'{self} has followers:')
                for follower in followers:
                    LOGGER.info(f'    - {follower}')
                    follower_tip_guide = follower.get_tip_guide()
                    LOGGER.info('Adding parent constraint...')
                    pm.parentConstraint(self.pymel_limb, follower_tip_guide)
                    # matrix_constraint(self.pymel_limb, follower_tip_guide)
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))

        self.root.v.set(0)

    @abstractmethod
    def delete(self):
        pass
