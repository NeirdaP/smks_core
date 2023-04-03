import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .abstract_guide_builder import \
    AbstractGuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .base_guide_builder import \
    BaseGuideBuilder
from smks_core.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.utils.maya.attributes import add_attr

from smks_core.utils.maya.axes import show_local_axes
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.maya.shaders import assign_lambert

from smks_core.rigging import create
from smks_core.rigging.create.shape import create_shape
from smks_core.rigging.elements import RigElements

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    SegmentsError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuideParentError
from smks_core.utils.maya.xforms import get_distance_between_items, \
    get_end_position
from smks_core.utils.python.math_tools import is_close


class GuideBuilder(BaseGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(GuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args = {'core_name': self.limb_name, 'side': self.side_name}
        self.naming_args = dict(self.name_args)
        self.naming_args['naming_convention'] = self.naming_convention

        self._guides = []
        self.GUIDE_SHADER_NAME = 'guides_lambert'
        self.GUIDE_SHADER_ALPHA = (.922078, ) * 3
        self.GUIDE_SHADER_INCANDESCENCE = (0.0324675, 0.0112143, 0)

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.
        self.periodic = False

    @property
    def root_guides(self):
        return self.root.get_guides()

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError('Expected a single root_guide, got {}'.format(
                len(root_guides)))
        return root_guides[0]

    @property
    def parent_guides(self):
        return self.parent_pymel_limb.get_guides()

    @property
    def parent_tip_guide(self):
        return self.parent_pymel_limb.get_tip_guide()

    @property
    def parent_last_guide(self):
        return self.parent_guides[-1]

    @property
    def parent_guide_joints(self):
        return self.parent_pymel_limb.get_guide_joints()

    @property
    def parent_last_guide_joint(self):
        LOGGER.debug('Returning self.parent_guide_joints: {}'.format(
            self.parent_guide_joints))
        parent_last_guide_joint = self.parent_guide_joints[-1]
        LOGGER.debug('Returning parent_last_guide_joint: {}'.format(
            parent_last_guide_joint))
        return parent_last_guide_joint

    @property
    def guide_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.GUIDE_JOINTS)

    @property
    def radius(self):
        return self.pymel_limb.radius.get()

    @property
    def parent_radius(self):
        return self.parent_pymel_limb.radius.get()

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
        arc_length = self._create_node(
            'arcLengthDimension', extra_part=f'{i}', parent=curve_transform,
            pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
        arc_length.uParamValue.set(i)
        pm.connectAttr(curve_shape.worldSpace[0], arc_length.nurbsGeometry)
        arc_length.v.set(False)
        return arc_length

    def _create_curve_from_guides(self, guides, side=None, extra_part=''):
        """
        :param guides: set of guides
        :type guides:
        :param side:
        :type side:
        :param extra_part:
        :type extra_part:
        :return:
        :rtype:
        """
        curve_name = self.naming_convention.get_name(self.pymel_limb.label,
                                                     RigElements.NURBS_CURVE,
                                                     side=side,
                                                     extra_part=extra_part)
        nurbs_curve = pm.curve(n=curve_name, d=1, periodic=self.periodic,
                               **get_curve_dict_from_transforms(guides))

        self.pymel_limb.connect_multi_element(nurbs_curve,
                                              AttributesEnum.GUIDE_SYSTEM_NODES)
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
                    extra_part = '{}square_corner{}'.format(extra_part, i)
                    square_locator = create.locator(
                        core_name=self.limb_name,
                        side=self.side_name,
                        parent=self.base_guide,
                        naming_convention=self.naming_convention,
                        extra_part=extra_part
                    )
                    square_locator_shape = square_locator.getShape()
                    pm.connectAttr(
                        square_locator_shape.worldPosition[0],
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
            raise ValueError('Expected 3 or 4 vertices, got {}'.format(
                vertices))

        lambert_shader = assign_lambert(
            [poly_plane, ], self.GUIDE_SHADER_NAME, use_existing=True)
        lambert_shader.transparency.set(self.GUIDE_SHADER_ALPHA)
        lambert_shader.incandescence.set(self.GUIDE_SHADER_INCANDESCENCE)
        pm.parent(poly_plane, self.guide_helpers_grp)
        self.pymel_limb.connect_multi_element(
            poly_plane, AttributesEnum.GUIDE_SYSTEM_NODES)

        return poly_plane

    @staticmethod
    def _set_follower_display(parent_tip_guide):
        """
        Define given parent_tip_guide as a follower, which means that user
        won't able to directly interact with it.
        :param parent_tip_guide:
        :type parent_tip_guide:
        """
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
        parent_guide = self.parent_tip_guide
        if parent_guide is None:
            parent_guide = self.parent_last_guide
        else:
            # if parent has only one child, then set it to follow mode
            if len(self.parent_pymel_limb.get_children()) == 1 and \
                    self.auto_follow:
                self._set_follower_display(parent_guide)
                self.pymel_limb.add_follower(self.parent_pymel_limb)
                # parent leader_base_guide to follower_base_guide
                parent_guide = parent_guide.getParent()
        return parent_guide

    def _get_parent_limb_guide_joint(self):
        """
        :return: best parent's guide_joint, usually, last_guide_joint
        :rtype: Pymel instance of parent limb guide_joint node
        """
        if not self.parent_pymel_limb:
            return None
        if self.parent_pymel_limb.otherType.get() == PymonkEnum.ROOT:
            return self.guide_joints_grp
        else:
            return self.parent_last_guide_joint

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        parent = self.guides[-1] if i else self._get_parent_limb_guide()
        extra_part = str(i + 1) if self.limb_segments > 1 else ''
        self._create_guide_node(extra_part=extra_part, parent=parent)

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it ti the pymel_Limb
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
            raise SegmentsError('Expected at least 3 guides to create '
                                'periodic curve, got {}.'.format(len(guides)))

        # create nurbs curve with 1 point for each guide
        self._create_curve_from_guides(guides=guides)

    def _set_guides_color(self):
        """
        Set color for each guide node, based on their position in the limb
        """
        self._set_guide_color(self.base_guide)
        self._set_guide_color(self.tip_guide)
        self._set_guide_color(self.up_guide)
        for split_guide in self.split_guides:
            self._set_guide_color(split_guide)

    def _get_node_position(self, start_position, direction_vector):
        return get_end_position(start_position, direction_vector, self.length)

    # def _create_reverse_foot_guides(self):
    #     bp = self.base_position
    #     length = self.length
    #     width = self.width
    #     rf_elements = (
    #         ['heel', (bp[0], 0, bp[2])],
    #         ['in', (bp[0] - width * .5, 0, bp[2] + length * .5)],
    #         ['swing', (bp[0], 0, bp[2] + length * .5)],
    #         ['out', (bp[0] + width * .5, 0, bp[2] + length * .5)]
    #     )
    #     for i, (extra_part, position) in enumerate(rf_elements):
    #         parent = self.rf_guides[-1] if i else None
    #         self._create_guide_node(extra_part=extra_part, parent=parent)

    def _get_default_split_position(self, i, splits_amount):
        """
        Calculate split position base on guide index, splits amount on the
        limb, limb direction, limb up direction and base limb position.
        :return: split 3d position
        :rtype: list
        """
        LOGGER.debug('Calculating split_position for {}..'.format(
            self.name_args))
        LOGGER.debug('self.direction: {}'.format(self.direction))
        LOGGER.debug('self.up_direction: {}'.format(self.up_direction))
        LOGGER.debug('self.base_position: {}'.format(
            self.base_position))

        split_position = [
            (dir_ * self.length * (i + 1) / splits_amount) + _base +
            (up_ * .02 * self.length)
            for dir_, up_, _base
            in zip(self.direction, self.up_direction,
                   self.base_position)]
        LOGGER.debug('split_position: {}'.format(split_position))
        return split_position

    @staticmethod
    def _get_guide_memory(guides_memory, i):
        try:
            return guides_memory[i]
        except IndexError as e:
            LOGGER.warning(str(e))
            return None

    def _get_split_position(self, i, splits_amount, guide_memory=None):
        """
        Get split guide position either from optional guide_memory's world
        position, or based on the split guide index and the amount of splits in
        the limb.
        :param i: split index
        :type i: int
        :param splits_amount: amount of splits in the limb
        :type splits_amount: int
        :param guide_memory: optional maya transform node
        :type guide_memory: pm.nt.Transform, pm.nt.Joint
        :return: 3d vector
        :rtype: list
        """
        if guide_memory:
            LOGGER.info(f'Getting split_guide position from guide_memory'
                        f' {guide_memory}...')
            return pm.xform(guide_memory, q=True, ws=True, t=True)
        else:
            LOGGER.info(f'Getting default split_guide position...')
            return self._get_default_split_position(i, splits_amount)

    def _create_base_and_split_guides(self, limb_segments):
        for i in range(limb_segments):
            self._create_base_or_split_node(i)

    def _create_tip_and_up_guides(self, limb_type, base_guide):
        LOGGER.info(f'Creating tip and up guides for pymel_limb '
                    f'{self.pymel_limb}...')
        if limb_type != PymonkEnum.ROOT:
            tip_guide = self._create_tip_guide(base_guide)
            up_guide = self._create_up_guide(base_guide)
            return tip_guide, up_guide
        else:
            return tuple()

    def _place_base_guide(self):
        """
        Place base guide.
        """
        pm.xform(self.base_guide, ws=True, t=self.base_position)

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

    def _constrain_pymel_limb(self):
        # matrix_constraint(self.base_guide, self.pymel_limb)
        pm.parentConstraint(self.base_guide, self.pymel_limb)

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        pymel_limb = self.pymel_limb
        length = self.length
        limb_segments = self.limb_segments
        limb_type = self.limb_type

        self._create_base_and_split_guides(limb_segments)
        base_guide = self.base_guide

        self._constrain_pymel_limb()

        self._create_tip_and_up_guides(limb_type, base_guide)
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

        # # place split guides (constraint based)
        # self._place_and_constrain_split_guides()

        if len(self.guides) > 1:
            self._create_guide_curve()

            if self.limb_type == PymonkEnum.SOLE:
                poly_plane = self._create_plane(vertices=4)
            else:
                poly_plane = self._create_plane()
            up_guide.radius.set(0.25)

            for i, split_guide in enumerate(splits):
                split_guide.radius.set(0.75)
                pm.geometryConstraint(poly_plane, split_guide)

    def _create_guide_joints(self):
        guides = self.split_guides
        guides.insert(0, self.base_guide)
        # if self.ik_fk == 1 or self.pymel_limb.label == PymonkEnum.SOLE:
        #     guides.append(self.tip_guide)
        LOGGER.info('Creating joints for guides: {}'.format(guides))
        for i, guide in enumerate(guides):
            LOGGER.info('{}'.format(guide))
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(
                str(i + 1), parent=parent,
                pymonk_type=AttributesEnum.GUIDE_JOINTS)
            joint.radius.set(self.pymel_limb.radius.get())
            show_local_axes(joint)
            # self.pymel_limb.connect_multi_element(joint,
            #                                       AttributesEnum.GUIDE_JOINTS)
            # if not ((self.ik_fk == 1 or
            #          self.pymel_limb.otherType.get() == PymonkEnum.SOLE)
            #         and guide == self.tip_guide):
            pm.pointConstraint(guide, joint)

            # orient guide_joint
            sign = -1 if guide == self.tip_guide else 1
            pm.aimConstraint(self.guides[i + sign], joint,
                             aimVector=[sign * _ for _ in self.aim_vector],
                             upVector=self.up_vector,
                             worldUpType='object',
                             worldUpObject=self.up_guide)

    def _restore_guides_position(self):
        splits = self.split_guides
        split_joints = self.split_guide_joints

        if len(self.guides) > 1:

            splits_amount = len(splits) + 1
            try:
                guides_memory = self.guides_memory
            except AttributeError as e:
                LOGGER.warning(str(e))
                guides_memory = []

            LOGGER.info('Restoring guide position and guide_joint radius...')
            for i, (split_guide, split_joint) in enumerate(
                    zip(splits, split_joints)):
                split_guide.radius.set(0.75)

                guide_memory = self._get_guide_memory(guides_memory, i)
                split_position = self._get_split_position(i, splits_amount,
                                                          guide_memory)

                pm.xform(split_guide, ws=True, t=split_position)
                if guide_memory:
                    guide_memory_shape = guide_memory.getShape()
                    LOGGER.info(
                        f'Restoring split_joint {split_joint} radius from '
                        f'guide_memory shape {guide_memory_shape}.')
                    split_joint.radius.set(guide_memory_shape.localScaleX.get())

    def _create_guide_controllers(self):
        for i, guide_joint in enumerate(self.guide_joints):
            size = guide_joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
            shapes = create_shape(
                shape_type=RigElements.shape_type(RigElements.CONTROLLER),
                transform=guide_joint,
                shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
                shape_direction=self.aim_vector,
                scale=(size, ) * 3,
                name=guide_joint,
                line_width=PymonkEnum.CONTROLLER_WIDTH)

            for j, shape in enumerate(shapes):
                LOGGER.info(f'PymonkEnum.DEFAULT_FK_CONTROLLER:'
                            f' {PymonkEnum.DEFAULT_FK_CONTROLLER}')
                if PymonkEnum.DEFAULT_FK_CONTROLLER == ShapePresets.CIRCLE:
                    make_circle_node = self._create_node(
                        'makeNurbCircle', extra_part=f'{i + 1}_jntShape{j}',
                        pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
                    pm.connectAttr(make_circle_node.outputCurve, shape.create)
                    pm.connectAttr(guide_joint.radius, make_circle_node.radius)
                    pm.connectAttr(self.pymel_limb.aim_vector,
                                   make_circle_node.normal)
                    if not i:
                        self.pymel_limb.connect_attr(
                            make_circle_node.radius, 'radius')
                set_color(shape, self.color)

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

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        self._pre_create()
        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()
        self._restore_guides_position()

    def delete(self):
        pass

    def post_create(self):
        # restore leader connections
        leader_pymel_limb = self.pymel_limb.get_leader()
        if leader_pymel_limb and self.tip_guide:
            new_best_parent = self.base_guide
            pm.parent(self.tip_guide, new_best_parent)
            pm.parentConstraint(leader_pymel_limb, self.tip_guide)
            if leader_pymel_limb.get_guides():
                self._set_follower_display(self.tip_guide)
                # parent leader_base_guide to follower_base_guide
                pm.parent(leader_pymel_limb.get_base_guide(), new_best_parent)

        # restore follower connections
        try:
            followers = self.pymel_limb.get_followers()
            if followers:
                for follower in followers:
                    follower_tip_guide = follower.get_tip_guide()
                    pm.parentConstraint(self.pymel_limb, follower_tip_guide)
                    # matrix_constraint(self.pymel_limb, follower_tip_guide)
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))

        self.root.v.set(0)
