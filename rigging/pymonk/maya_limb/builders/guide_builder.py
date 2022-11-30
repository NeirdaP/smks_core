import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.utils.maya import display
from smks_core.utils.maya.constraint import get_weight_alias_list

from smks_core.rigging import create
from smks_core.rigging.elements import RigElements

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.maya.shaders import assign_lambert
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    LimbLengthError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import  \
    UpGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    TipGuideError

from .base_builder import BaseBuilder


ROOT_GRP = 'bodyTemplate_root_grp'
SUFFIX_GRP = '_grp'
SUFFIX_GUIDE = '_guide'
SUFFIX_LOC = '_loc'
LOC_GRP = 'loc_grp'
GUIDES_GRP = 'guides_grp'
SYSTEM_GRP = 'system_grp'
RADIUS = 0.8

BASE_GROUPS = [
    ROOT_GRP,
    LOC_GRP,
    GUIDES_GRP,
    SYSTEM_GRP,
]


class GuideBuilder(BaseBuilder):
    class GuideColors:
        BASE = 'green'
        SPLIT = 'light blue'
        TIP = 'yellow'
        UP = 'orange'

    def __init__(self, pymel_limb):
        super(GuideBuilder, self).__init__(pymel_limb)
        # self._asset_height = None
        self._guides = []
        self.guide_kwargs = {
            'core_name': self.limb_name,
            'naming_convention': self.naming_convention,
            'side': self.side_name,
        }
        self.GUIDE_SHADER_NAME = 'guides_lambert'
        self.GUIDE_SHADER_ALPHA = (.922078, ) * 3
        self.GUIDE_SHADER_INCANDESCENCE = (0.0324675, 0.0112143, 0)

    # @property
    # def asset_height(self):
    #     if self._asset_height is None:
    #         raise RuntimeError('Please specify an asset_height first.')
    #     else:
    #         return self._asset_height
    #
    # @asset_height.setter
    # def asset_height(self, value):
    #     """
    #     Property setter that prevents the frame size to be set lower than
    #     min_value of 0.01
    #     :param value: size value (should be greater than 0.01)
    #     :type value: float
    #     :raise ValueError: if given value is lower than min_value (0.01)
    #     """
    #     min_value = 0.01
    #     if value < min_value:
    #         raise ValueError(
    #             'asset_height can not be inferior to min_value {}'.format(
    #                 min_value))
    #     self._asset_height = value

    @property
    def guides_grp(self):
        return self.pymel_limb.get_guides_grp()

    @property
    def guide_helpers_grp(self):
        return self.pymel_limb.get_guide_helpers_grp()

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

    def _get_curve_guides(self, periodic):
        return self.guides if periodic else self.guides[:-1]

    @staticmethod
    def _get_curve_dict(guides, periodic):
        LOGGER.info('getting curve_points from guides position...')
        # force xform output into a tuple to be able to run set in the entire
        # list afterwards
        curve_points = [tuple(pm.xform(guide, q=True, ws=True, t=True))
                        for guide in guides]
        LOGGER.info('curve_points: {}'.format(curve_points))

        curve_dict = {}
        if periodic:
            different_coordinates = set(curve_points)
            LOGGER.info('different_coordinates: {}'.format(different_coordinates))
            different_coordinates_amount = len(different_coordinates)
            LOGGER.info('different_coordinates_amount: {}'.format(
                different_coordinates_amount))
            if different_coordinates_amount < 2:
                raise ValueError(
                    'Expected at least two different point coordinates for '
                    'periodicity, got {}'.format(different_coordinates_amount))
            # append first curve point again for periodicity
            curve_points.append(curve_points[0])
            curve_dict['k'] = [i for i in range(len(curve_points))]
        curve_dict['p'] = curve_points

        return curve_dict

    def _create_curve_from_guides(self,
                                  core_name,
                                  guides,
                                  side=None,
                                  extra_part='',
                                  periodic=False):

        curve_dict = self._get_curve_dict(guides, periodic)

        curve_name = self.naming_convention.get_name(
            core_name, 'nurbsCurve', side=side, extra_part=extra_part)
        LOGGER.info('pm.curve(n=\'{}\', periodic={}, **{})'.format(
            curve_name, periodic, curve_dict))
        nurbs_curve = pm.curve(
            n=curve_name, d=1, periodic=periodic, **curve_dict)
        pm.parent(nurbs_curve, self.guide_helpers_grp)

        return nurbs_curve

    def _create_plane(self, side=None, extra_part=''):
        LOGGER.info('getting curve_points from guides position...')
        core_name = self.pymel_limb.label
        # force xform output into a tuple to be able to run set in the entire
        # list afterwards

        plane_points = [(0, 0, 0), ] * 3
        plane_name = self.naming_convention.get_name(
            core_name, 'system_mesh', side=side, extra_part=extra_part)

        poly_plane, poly_create_node = pm.polyCreateFacet(
            n=plane_name, p=plane_points)
        poly_plane = pm.PyNode(poly_plane)
        poly_create_node = pm.PyNode(poly_create_node)
        LOGGER.info('poly_plane: {} ({})'.format(poly_plane, type(poly_plane)))
        LOGGER.info('poly_create_node: {} ({})'.format(
            poly_create_node, type(poly_create_node)))
        poly_shape = poly_plane.getShape(type='mesh')
        for i, guide in enumerate(
                [self.base_guide, self.tip_guide, self.up_guide]):
            locator_shape = guide.getShape(type='locator')
            pm.connectAttr(locator_shape.worldPosition[0], poly_shape.pnts[i])

        lambert_shader = assign_lambert(
            [poly_plane, ], self.GUIDE_SHADER_NAME, use_existing=True)
        lambert_shader.transparency.set(self.GUIDE_SHADER_ALPHA)
        lambert_shader.incandescence.set(self.GUIDE_SHADER_INCANDESCENCE)

        LOGGER.info('Parenting {} to {}'.format(poly_plane,
                                                self.guide_helpers_grp))
        pm.parent(poly_plane, self.guide_helpers_grp)

        return poly_plane

    def _create_guides_grp(self):
        """
        create a new group and connect it in the PymelLimb.guides_grp attribute
        """
        guides_grp = create.group(
            'guides', naming_convention=self.naming_convention)
        self.pymel_limb.connect_element(guides_grp, AttributesEnum.GUIDES_GRP)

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
        self.pymel_limb.connect_element(guide_helpers_grp,
                                        AttributesEnum.GUIDE_HELPERS_GRP)

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        self._create_guide_node(
            extra_part=str(i + 1) if self.limb_segments > 1 else '')

    def _create_tip_node(self):
        """
        Create a tip guide node
        """
        self._create_guide_node(extra_part='tip')
        tip_guide = self.guides[-1]
        LOGGER.info('Created tip_guide: {}'.format(tip_guide))
        tip_guide.addAttr('tip', at='bool')

    def _create_up_node(self):
        """
        Create an up guide node
        """
        self._create_guide_node(extra_part='up')
        up = self.guides[-1]
        LOGGER.info('Created up_guide: {}'.format(up))
        up.addAttr('up', at='bool')

    def _create_guide_node(self, extra_part):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        guide_kwargs = dict(self.guide_kwargs)
        if self.limb_type == PymonkEnum.ROOT:
            guide_kwargs['extra_part'] = ''
            guide = create.frame(
                parent=self.guides_grp, scale=(self.length,) * 3,
                **guide_kwargs)
        else:
            guide_kwargs['extra_part'] = extra_part
            guide = create.guide(
                parent=self.parent_guides[-1], scale=[1, ] * 3, **guide_kwargs)
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_element(guide, AttributesEnum.GUIDES)

    def _create_guide_curve(self, periodic=False):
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
        # create nurbs curve with n points
        guides = self._get_curve_guides(periodic)
        guide_curve = self._create_curve_from_guides(
            core_name=self.pymel_limb.label, guides=guides, periodic=periodic)
        self.pymel_limb.connect_element(
            guide_curve, AttributesEnum.GUIDE_SYSTEM_NODES)
        curve_shape = guide_curve.getShape(type=MayaShapes.NURBS_CURVE)

        # connect nurbs point with guide world space position
        for i, guide in enumerate(guides):
            locator_shapes = guide.getShapes(type=MayaShapes.LOCATOR)
            pm.connectAttr(locator_shapes[0].worldPosition[0],
                           curve_shape.controlPoints[i])

    def _set_guides_color(self):
        """
        Set color on each guide node and add a link curve between nodes
        :return:
        :rtype:
        """
        display.set_color(self.base_guide, color=self.GuideColors.BASE)

        if self.tip_guide:
            display.set_color(self.tip_guide, color=self.GuideColors.TIP)

        if self.up_guide:
            display.set_color(self.up_guide, color=self.GuideColors.UP)

        split_guides = self.split_guides
        if split_guides:
            for split_guide in split_guides:
                display.set_color(split_guide, color=self.GuideColors.SPLIT)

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

        if self.limb_type != PymonkEnum.ROOT:
            self._create_tip_node()
            self._create_up_node()

        self._set_guides_color()

        guides = self.guides
        LOGGER.info('Created {} guides: {}'.format(len(guides), guides))

        base_guide = self.base_guide

        # place root guide
        base_position = pm.xform(self.pymel_limb, q=True, ws=True, t=True)
        LOGGER.info('base_position: {}'.format(base_position))
        pm.xform(base_guide, ws=True, t=base_position)

        # get parent_position
        parent = self.pymel_limb.getParent()
        if parent:
            parent_position = pm.xform(parent, q=True, ws=True, t=True)
            LOGGER.info('parent_position: {}'.format(parent_position))
        else:
            parent_position = (0, 0, 0)

        if not len(guides) > 1:
            LOGGER.info('Limb {} has only 1 guide.'.format(self.pymel_limb))
            return

        splits = self.split_guides
        tip_guide = self.tip_guide
        up_guide = self.up_guide

        # place tip guide
        LOGGER.info('self.direction: {}'.format(self.direction))
        LOGGER.info('self.up_direction: {}'.format(self.up_direction))
        LOGGER.info('self.length: {}'.format(self.length))

        tip_position = [
            dir_ * self.length + r_pos
            for dir_, r_pos in zip(self.direction, base_position)]
        LOGGER.info('tip_position: {}'.format(tip_position))
        pm.xform(tip_guide, ws=True, t=tip_position)

        # place up guide
        up_position = [
            dir_ * self.length + r_pos
            for dir_, r_pos in zip(self.up_direction, base_position)]
        LOGGER.info('tip_position: {}'.format(tip_position))
        pm.xform(up_guide, ws=True, t=up_position)

        # # place split guides
        # guide_kwargs = dict(self.guide_kwargs)
        # for i, split in enumerate(splits):
        #     split_number = i + 2
        #     slide_attribute = add_attr(split, 'double', 'slide')
        #     bend_attribute = add_attr(split, 'double', 'bend')
        #     break_attribute = add_attr(split, 'double', 'break')
        #     constrained_null = self.create_node(
        #         RigElements.NULL, extra_part='{}_constrained'.format(split_number))
        #     offset_null = self.create_node(
        #         RigElements.NULL, extra_part='{}_offset'.format(split_number))
        #     pm.parent(offset_null, constrained_null)
        #
        #     LOGGER.info('Applying constraint from {} & {} on {}'.format(base_guide, tip_guide, constrained_null))
        #     constraint = pm.pointConstraint(base_guide, tip_guide, constrained_null)
        #     pm.connectAttr(bend_attribute, offset_null.tz)
        #     pm.connectAttr(break_attribute, offset_null.ty)
        #     pm.parentConstraint(offset_null, split)
        #     slide_offset_adl = self.create_node(
        #         'addDoubleLinear', extra_part='{}_slide_offset'.format(
        #             split_number))
        #     slide_normalize_mdl = self.create_node(
        #         'multDoubleLinear', extra_part='{}_slide_normalize'.format(
        #             split_number))
        #     slide_reverse = self.create_node(
        #         'reverse', extra_part='{}_slide_reverse'.format(split_number))
        #     constraint_weights = get_weight_alias_list(constraint)
        #     LOGGER.info('constraint_weights: {}'.format(constraint_weights))
        #     if len(constraint_weights) != 2:
        #         raise RuntimeError('Expected a 2 weights constraint, '
        #                            'got {}'.format(len(constraint_weights)))
        #
        #     # offset value by 10
        #     pm.connectAttr(slide_attribute, slide_offset_adl.input1)
        #     slide_offset_adl.input2.set(10)
        #
        #     # multiply value for normalization
        #     pm.connectAttr(slide_offset_adl.output, slide_normalize_mdl.input1)
        #     slide_normalize_mdl.input2.set(0.05)
        #     pm.connectAttr(slide_normalize_mdl.output, slide_reverse.inputX)
        #
        #     # connect into constraint weights
        #     pm.connectAttr(slide_reverse.outputX, constraint_weights[0])
        #     pm.connectAttr(slide_normalize_mdl.output, constraint_weights[1])

        if len(self.guides) > 1:
            self._create_guide_curve()

            poly_plane = self._create_plane()
            up_guide.radius.set(0.25)

            splits_amount = len(splits) + 1
            for i, split_guide in enumerate(splits):
                split_guide.radius.set(0.75)
                pm.geometryConstraint(poly_plane, split_guide)
                split_position = [
                    (dir_ * self.length * (i + 1) / splits_amount) + _base +
                    (up_ * .02 * self.length)
                    for dir_, up_, _base
                    in zip(self.direction, self.up_direction, base_position)]
                LOGGER.info('split_position: {}'.format(split_position))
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
        self.root.v.set(0)

    def connect(self):
        """
        Connect guides
        :return:
        :rtype:
        """
        self.child_pymel_limb


    # def set_inbetween(aim_null, guide, i, items, guides, smart_offset=False):
    #     """Turn given guide into an in-between guide."""
    #     length = get_chain_length(items)
    #     root_guide = guides[items[0]]
    #     tip_guide = guides[items[-1]]
    #     segments_amount = len(items) - 1
    #     display.set_color(guide, 'light blue')
    #     pt_const = pm.pointConstraint(root_guide, tip_guide, guide, mo=False)[0]
    #     LOGGER.info('{}pt_const: {}'.format(SPACE * 3, pt_const))
    #
    #     guide = pm.parent(guide, aim_null)[0]
    #
    #     # Rig Slide
    #     if smart_offset:
    #         # Try to find to best offset to fit item's original position
    #         root_dist = get_chain_length(items[:i + 1])
    #         LOGGER.info('{}root_dist: {}'.format(SPACE * 4, root_dist))
    #
    #         tip_dist = get_chain_length(items[i:])
    #         LOGGER.info('{}tip_dist: {}'.format(SPACE * 4, tip_dist))
    #
    #         if (root_dist + tip_dist) > length:
    #             raise RuntimeError(
    #                 'segment distances sum is longer than total length')
    #         root_ratio = root_dist / length
    #         # tip_ratio = tip_dist / length
    #     else:
    #         # default even offset
    #         root_ratio = i * (1.0 / segments_amount)
    #         # tip_ratio = (segments_amount - i) * (1.0 / segments_amount)
    #
    #     slide_attr = attributes.add_attr(
    #         guide,
    #         attr_type='double', ln='slide', min_value=0,
    #         max_value=10, dv=root_ratio * 10)
    #
    #     slide_pma = pm.createNode(
    #         'plusMinusAverage', n='{}_slide_pma'.format(guide))
    #     pm.setAttr('{}.operation'.format(slide_pma), 2)
    #     pm.setAttr('{}.input1D[0]'.format(slide_pma), 10)
    #     pm.connectAttr(slide_attr, '{}.input1D[1]'.format(slide_pma))
    #     slide_out_attr = '{}.output1D'.format(slide_pma)
    #
    #     weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
    #     LOGGER.info('{}weight_aliases:'.format(SPACE * 4))
    #     for alias, attr in zip(weight_aliases, [slide_out_attr, slide_attr]):
    #         LOGGER.info('{}- {}: {}'.format(SPACE * 5, alias, attr))
    #         pm.connectAttr(attr, '{}.{}'.format(pt_const, alias))
    #
    #     # Rig Offsets
    #     # pm.connectAttr(slide_out_attr, '{}.tx'.format(guide))
    #
    #     for attr_name, axis in (['offset', 'Y'], ['break_offset', 'Z']):
    #         offset_attr = attributes.add_attr(
    #             guide, attr_type='double', ln=attr_name)
    #         attr = '{}.offset{}'.format(pt_const, axis)
    #         pm.connectAttr(offset_attr, attr)
    #         pm.setAttr(attr, lock=True)