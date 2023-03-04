import pymel.core as pm

from smks_core.logging import LOGGER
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
    LimbLengthError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuideParentError

from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder


class GuideBuilder(BaseBuilder):
    class GuideColors:
        BASE = 'green'
        SPLIT = 'light blue'
        TIP = 'yellow'
        UP = 'orange'

    def __init__(self, pymel_limb, limb_settings):
        super(GuideBuilder, self).__init__(pymel_limb, limb_settings)
        self._guides = []
        self.guide_kwargs = {
            'core_name': self.limb_name,
            'naming_convention': self.naming_convention,
            'side': self.side_name,
        }
        self.GUIDE_SHADER_NAME = 'guides_lambert'
        self.GUIDE_SHADER_ALPHA = (.922078, ) * 3
        self.GUIDE_SHADER_INCANDESCENCE = (0.0324675, 0.0112143, 0)

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.
        self.periodic = False

    @property
    def guides_grp(self):
        return self.pymel_limb.get_guides_grp()

    @property
    def guide_helpers_grp(self):
        return self.pymel_limb.get_guide_helpers_grp()

    @property
    def guide_joints_grp(self):
        return self.pymel_limb.get_guide_joints_grp()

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
        LOGGER.info('Returning self.parent_guide_joints: {}'.format(
            self.parent_guide_joints))
        parent_last_guide_joint = self.parent_guide_joints[-1]
        LOGGER.info('Returning parent_last_guide_joint: {}'.format(
            parent_last_guide_joint))
        return parent_last_guide_joint

    @property
    def guide_joints(self):
        return self.pymel_limb.get_guide_joints()

    def _get_curve_dict(self, guides):
        """
        :param guides: guides to build curve from (1 guide par curve point)
        :type guides: list
        :return: Maya curve creation dict based on given guides and
        self.periodic state
        :rtype: dict
        """
        # force xform output into a tuple to be able to run set in the entire
        # list afterwards
        curve_points = [tuple(pm.xform(guide, q=True, ws=True, t=True))
                        for guide in guides]

        curve_dict = {}
        if self.periodic:
            different_coordinates = set(curve_points)
            different_coordinates_amount = len(different_coordinates)
            if different_coordinates_amount < 2:
                raise ValueError(
                    'Expected at least two different point coordinates for '
                    'periodicity, got {}'.format(different_coordinates_amount))
            # append first curve point again for periodicity
            curve_points.append(curve_points[0])
            curve_dict['k'] = [i for i in range(len(curve_points))]
        curve_dict['p'] = curve_points

        return curve_dict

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
        curve_dict = self._get_curve_dict(guides)

        curve_name = self.naming_convention.get_name(
            self.pymel_limb.label, 'nurbsCurve', side=side,
            extra_part=extra_part)
        nurbs_curve = pm.curve(
            n=curve_name, d=1, periodic=self.periodic, **curve_dict)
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
                pm.connectAttr(locator_shape.worldPosition[0], poly_shape.pnts[i])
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

    def _create_guides_grp(self):
        """
        create a new group and connect it in the PymelLimb.guides_grp attribute
        """
        guides_grp = create.group(
            'guides', naming_convention=self.naming_convention)
        self.pymel_limb.connect_multi_element(guides_grp, AttributesEnum.GUIDES_GRP)

    def _create_guide_helpers_grp(self):
        """
        create a new group and connect it in the PymelLimb.guide_helpers_grp
        attribute
        """
        guide_helpers_grp = create.group(
            'guide_helpers',
            naming_convention=self.naming_convention,
            parent=self.guides_grp
        )
        guide_helpers_grp.overrideEnabled.set(1)
        guide_helpers_grp.overrideDisplayType.set(2)
        self.pymel_limb.connect_multi_element(guide_helpers_grp,
                                              AttributesEnum.GUIDE_HELPERS_GRP)

    def _create_guide_joints_grp(self):
        """
        create a new group and connect it in the PymelLimb.guide_helpers_grp
        attribute
        """
        guide_joints_grp = create.group(
            'guide_joints',
            naming_convention=self.naming_convention,
            parent=self.guides_grp
        )
        # guide_helpers_grp.overrideEnabled.set(1)
        # guide_helpers_grp.overrideDisplayType.set(2)
        self.pymel_limb.connect_multi_element(guide_joints_grp,
                                              AttributesEnum.GUIDE_JOINTS_GRP)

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
            if len(self.parent_pymel_limb.get_children()) == 1:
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
        guide = self._create_guide_node(
            extra_part=str(i + 1) if self.limb_segments > 1 else '',
            parent=parent
        )

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        guide_kwargs = dict(self.guide_kwargs)
        if self.limb_type == PymonkEnum.ROOT:
            guide_kwargs['extra_part'] = ''
            guide = create.frame(
                parent=self.guides_grp,
                scale=(self.length,) * 3,
                **guide_kwargs
            )
        else:
            if not parent:
                raise MissingGuideParentError(
                    'Expected a parent, got {}'.format(parent))
            guide_kwargs['extra_part'] = extra_part
            guide = create.guide(
                parent=parent,
                scale=[1, ] * 3,
                **guide_kwargs
            )
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide

    def _create_tip_guide(self):
        """
        Create a tip guide node
        """
        guide = self._create_guide_node(extra_part='tip', parent=self.base_guide)
        guide.addAttr('tip', at='bool')

    def _create_up_guide(self):
        """
        Create an up guide node
        """
        guide = self._create_guide_node(extra_part='up', parent=self.base_guide)
        guide.addAttr('up', at='bool')

    def _create_guide_curve(self):
        """
        Create a nurbs curve with as many points as there are guides in
        self.guides
        :return: NurbsCurve transform
        :rtype: pn.nt.Transform
        :raise LimbLengthError: if self.limb_segments is not at least equals 2
        """
        if len(self.guides) < 2:
            raise LimbLengthError('Guide curve can only be created on limb '
                                  'guide with 2 or more nodes.')
        # define the set of guides (depending on periodic mode)
        guides = self.guides if self.periodic else self.guides[:-1]

        if len(guides) < 3 and self.periodic:
            raise LimbLengthError('Expected at least 3 guides to create '
                                  'periodic curve, got {}.'.format(len(guides)))

        # create nurbs curve with 1 point for each guide
        guide_curve = self._create_curve_from_guides(guides=guides)
        self.pymel_limb.connect_multi_element(
            guide_curve, AttributesEnum.GUIDE_SYSTEM_NODES)
        curve_shape = guide_curve.getShape(type=MayaShapes.NURBS_CURVE)

        # connect nurbs point with guide world space position
        for i, guide in enumerate(guides):
            locator_shapes = guide.getShapes(type=MayaShapes.LOCATOR)
            pm.connectAttr(locator_shapes[0].worldPosition[0],
                           curve_shape.controlPoints[i])

    def _set_guides_color(self):
        """
        Set color for each guide node, based on their position in the limb
        """
        set_color(self.base_guide, color=self.GuideColors.BASE)

        if self.tip_guide:
            set_color(self.tip_guide, color=self.GuideColors.TIP)

        if self.up_guide:
            set_color(self.up_guide, color=self.GuideColors.UP)

        split_guides = self.split_guides
        if split_guides:
            for split_guide in split_guides:
                set_color(split_guide, color=self.GuideColors.SPLIT)

    @staticmethod
    def _get_position(start_position, direction_vector, length):
        return [
            dir_ * length + r_pos
            for dir_, r_pos in zip(direction_vector, start_position)]

    def _get_node_position(self, start_position, direction_vector):
        return self._get_position(start_position, direction_vector, self.length)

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

    def _create_guide_joints(self):
        if self.limb_type == PymonkEnum.ROOT:
            self._create_guide_joints_grp()
            return

        guides = self.split_guides
        up_guide = self.up_guide
        aim_vector = self.aim_vector
        up_vector = self.up_vector
        LOGGER.info('up_guide: {}'.format(up_guide))
        guides.insert(0, self.base_guide)
        if self.ik_fk == 1 or self.pymel_limb.label == 'sole':
            guides.append(self.tip_guide)
        LOGGER.info('Creating joints for guides: {}'.format(guides))
        for i, guide in enumerate(guides):
            LOGGER.info('{}'.format(guide))
            next_i = i + 1
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint_name = self._get_name('base_joint', extra_part=str(next_i))
            # joint_name = self.naming_convention.get_name(
            #     self.pymel_limb.label, 'base_joint', side=self.side_name,
            #     extra_part=str(i + 1)
            # )
            joint = pm.joint(
                n=joint_name, position=pm.xform(guide, q=True, ws=True, t=True))
            show_local_axes(joint)
            self.pymel_limb.connect_multi_element(joint, AttributesEnum.GUIDE_JOINTS)
            next_guide = self.guides[next_i]
            if not ((self.ik_fk == 1 or self.pymel_limb.label == 'sole')
                    and guide == self.tip_guide):
                pm.pointConstraint(guide, joint)
                pm.aimConstraint(next_guide, joint,
                                 aimVector=aim_vector,
                                 upVector=up_vector,
                                 worldUpType='object',
                                 worldUpObject=up_guide)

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
            for shape in shapes:
                set_color(shape, self.color)

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        if self.limb_type == PymonkEnum.ROOT:
            # Create a group to be root parent of all guides
            self._create_guides_grp()
            self._create_guide_helpers_grp()

        for i in range(self.limb_segments):
            self._create_base_or_split_node(i)

        # matrix_constraint(self.base_guide, self.pymel_limb)
        pm.parentConstraint(self.base_guide, self.pymel_limb)

        if self.limb_type != PymonkEnum.ROOT:
            self._create_tip_guide()
            self._create_up_guide()

        # if self.limb_type != PymonkEnum.FOOT:
        #     self._create_reverse_foot_guides()

        self._set_guides_color()

        guides = self.guides
        base_guide = self.base_guide

        # place root guide
        pm.xform(base_guide, ws=True, t=self.base_position)

        if not len(guides) > 1:
            return

        splits = self.split_guides
        tip_guide = self.tip_guide
        up_guide = self.up_guide

        # place tip and up guide
        pm.xform(tip_guide, ws=True, t=self._get_node_position(
            self.base_position, self.direction))
        pm.xform(up_guide, ws=True, t=self._get_node_position(
            self.base_position, self.up_direction))

        # # place split guides (constraint based)
        # self._place_and_constrain_split_guides()

        if len(self.guides) > 1:
            self._create_guide_curve()

            if self.limb_type == PymonkEnum.SOLE:
                poly_plane = self._create_plane(vertices=4)
            else:
                poly_plane = self._create_plane()
            up_guide.radius.set(0.25)

            splits_amount = len(splits) + 1
            for i, split_guide in enumerate(splits):
                split_guide.radius.set(0.75)
                pm.geometryConstraint(poly_plane, split_guide)

                # calculating split position
                LOGGER.debug('Calculating split_position for {}..'.format(
                    self.guide_kwargs))
                LOGGER.debug('self.direction: {}'.format(self.direction))
                LOGGER.debug('self.up_direction: {}'.format(self.up_direction))
                LOGGER.debug('self.base_position: {}'.format(self.base_position))

                split_position = [
                    (dir_ * self.length * (i + 1) / splits_amount) + _base +
                    (up_ * .02 * self.length)
                    for dir_, up_, _base
                    in zip(self.direction, self.up_direction,
                           self.base_position)]
                LOGGER.debug('split_position: {}'.format(split_position))

                guide_kwargs = self.guide_kwargs
                guide_kwargs['extra_part'] = 'tmp'

                # add a temporary locator to check the split_position
                # locator = create.locator(**guide_kwargs)
                # pm.xform(locator, ws=True, t=split_position)

                pm.xform(split_guide, ws=True, t=split_position)

    def create(self):
        """
        Create one or more guides from limb_loc stored data
        """
        # Check if some guides connected to limb_loc already exist
        if self.pymel_limb.get_guides():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingGuidesError(
                'Some guides already exist for Limb {}'.format(self.limb_name))

        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()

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
