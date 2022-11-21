# import maya.cmds as cmds
import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.utils.maya import display
from smks_core.utils.maya import xforms
from smks_core.rigging import create
from smks_core.rigging import DEFAULT_AIM_AXIS
from .base_builder import BaseBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.limb_settings import LimbSettings
# from smks_core.utils.maya.xforms import MayaXforms
from smks_core.utils.maya.shapes import MayaShapes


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


class MissingRootGuidesError(BaseException):
    def __init__(self, message):
        super(MissingRootGuidesError, self).__init__(message)


class ExistingGuidesError(BaseException):
    def __init__(self, message):
        super(ExistingGuidesError, self).__init__(message)


class LimbLengthError(BaseException):
    def __init__(self, message):
        super(LimbLengthError, self).__init__(message)


class GuideBuilder(BaseBuilder):
    class GuideColors():
        GREEN = 'green'
        YELLOW = 'yellow'
        BLUE = 'light blue'

    def __init__(self, pymel_limb):
        super(GuideBuilder, self).__init__(pymel_limb)
        self._asset_height = None
        self._guides = []

    @property
    def asset_height(self):
        if self._asset_height is None:
            raise RuntimeError('Please specify an asset_height first.')
        else:
            return self._asset_height

    @asset_height.setter
    def asset_height(self, value):
        """
        Property setter that prevents the frame size to be set lower than
        min_value of 0.01
        :param value: size value (should be greater than 0.01)
        :type value: float
        :raise ValueError: if given value is lower than min_value (0.01)
        """
        min_value = 0.01
        if value < min_value:
            raise ValueError(
                'asset_height can not be inferior to min_value {}'.format(
                    min_value))
        self._asset_height = value

    @property
    def guides_grp(self):
        return self.pymel_limb.get_guide_grp()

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

    # @property
    # def guides(self):
    #     return self.pymel_limb.get_guides()

    @property
    def guides(self):
        return self.pymel_limb.get_guides()

    @property
    def parent_guides(self):
        return self.parent_pymel_limb.get_guides()

    def _create_curve(self, core_name, curve_points, side=None, extra_part=''):
        curve_name = self.naming_convention.get_name(
            core_name, 'nurbsCurve', side=side, extra_part=extra_part)
        nurbs_curve = pm.curve(n=curve_name, d=1, p=curve_points)
        pm.parent(nurbs_curve, self.guides_grp)

        return nurbs_curve

    def _create_guides_grp(self):
        # for name in BASE_GROUPS:
        #     self.create_group(name)
        guides_grp = create.group(
            'guides', naming_convention=self.naming_convention)
        self.pymel_limb.connect_element(guides_grp, AttributesEnum.GUIDE_GRP)

    def _get_segment_color_from_index(self, i):
        """
        Return a color name base on both given index and limb_segments attribute
        :param i: current segment index
        :type i: int
        :return: color name
        :rtype: str
        """
        LOGGER.debug('Returning color for segment {}/{}'.format(
            i, self.limb_segments))
        if i == 0:
            return self.GuideColors.GREEN
        elif i == self.limb_segments - 1:
            return self.GuideColors.YELLOW
        else:
            return self.GuideColors.BLUE

    def _create_guide_node(self, i):
        """
        Create a single guide node
        Return an appropriate name for specific guide_node, base on the
        current segment value (i) and the total amount of segments the limb has.
        """
        color = self._get_segment_color_from_index(i)

        # Create Guide node
        guide_kwargs = {
            'core_name': self.limb_name,
            'naming_convention': self.naming_convention,
            'side': self.side_name,
            'extra_part': str(i + 1) if self.limb_segments > 1 else '',
        }

        if self.limb_type == PymonkEnum.ROOT:
            # Create base groups
            # self._create_base_groups()
            self._create_guides_grp()

            # Create Size Frame
            limb_settings = LimbSettings.get_from_pymel_limb(self.pymel_limb)
            LOGGER.info('Setting self.asset_height to {}...'.format(
                limb_settings.asset_height))
            self.asset_height = limb_settings.asset_height
            guide = create.frame(
                parent=self.guides_grp, scale=(self.asset_height, ) * 3,
                **guide_kwargs)
        else:
            guide = create.guide(
                parent=self.parent_guides[-1], scale=[1, ] * 3, **guide_kwargs)
        # Connect new guide to limb_loc specific attribute
        # self.add_and_link_limb_loc_attribute(guide, 'guide_system_nodes')
        LOGGER.info('guide: {}'.format(guide))
        self.pymel_limb.connect_element(guide, AttributesEnum.GUIDES)
        display.set_color(guide, color)

    def set_inbetween(aim_null, guide, i, items, guides, smart_offset=False):
        """Turn given guide into an in-between guide."""
        length = get_chain_length(items)
        root_guide = guides[items[0]]
        tip_guide = guides[items[-1]]
        segments_amount = len(items) - 1
        display.set_color(guide, 'light blue')
        pt_const = pm.pointConstraint(root_guide, tip_guide, guide, mo=False)[0]
        LOGGER.info('{}pt_const: {}'.format(SPACE * 3, pt_const))

        guide = pm.parent(guide, aim_null)[0]

        # Rig Slide
        if smart_offset:
            # Try to find to best offset to fit item's original position
            root_dist = get_chain_length(items[:i + 1])
            LOGGER.info('{}root_dist: {}'.format(SPACE * 4, root_dist))

            tip_dist = get_chain_length(items[i:])
            LOGGER.info('{}tip_dist: {}'.format(SPACE * 4, tip_dist))

            if (root_dist + tip_dist) > length:
                raise RuntimeError(
                    'segment distances sum is longer than total length')
            root_ratio = root_dist / length
            # tip_ratio = tip_dist / length
        else:
            # default even offset
            root_ratio = i * (1.0 / segments_amount)
            # tip_ratio = (segments_amount - i) * (1.0 / segments_amount)

        slide_attr = attributes.add_attr(
            guide,
            attr_type='double', ln='slide', min_value=0,
            max_value=10, dv=root_ratio * 10)

        slide_pma = pm.createNode(
            'plusMinusAverage', n='{}_slide_pma'.format(guide))
        pm.setAttr('{}.operation'.format(slide_pma), 2)
        pm.setAttr('{}.input1D[0]'.format(slide_pma), 10)
        pm.connectAttr(slide_attr, '{}.input1D[1]'.format(slide_pma))
        slide_out_attr = '{}.output1D'.format(slide_pma)

        weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
        LOGGER.info('{}weight_aliases:'.format(SPACE * 4))
        for alias, attr in zip(weight_aliases, [slide_out_attr, slide_attr]):
            LOGGER.info('{}- {}: {}'.format(SPACE * 5, alias, attr))
            pm.connectAttr(attr, '{}.{}'.format(pt_const, alias))

        # Rig Offsets
        # pm.connectAttr(slide_out_attr, '{}.tx'.format(guide))

        for attr_name, axis in (['offset', 'Y'], ['break_offset', 'Z']):
            offset_attr = attributes.add_attr(
                guide, attr_type='double', ln=attr_name)
            attr = '{}.offset{}'.format(pt_const, axis)
            pm.connectAttr(offset_attr, attr)
            pm.setAttr(attr, lock=True)

    def _create_guide_curve(self):
        """
        Create a nurbs curve with as many points as there are guides in
        self.guides
        :return: NurbsCurve transform
        :rtype: pn.nt.Transform
        :raise LimbLengthError: if self.limb_segments is not at least equals 2
        """
        if self.limb_segments <= 1:
            raise LimbLengthError('Guide curve shall always be created on '
                                  'more than 2 segment limbs.')
        # create nurbs curve with n points
        curve_points = [(0, 0, 0) for _ in self.guides]
        guide_curve = self._create_curve(core_name=self.pymel_limb.label,
                                         curve_points=curve_points)
        self.pymel_limb.connect_element(
            guide_curve, AttributesEnum.GUIDE_SYSTEM_NODES)
        curve_shape = guide_curve.getShape(type=MayaShapes.NURBS_CURVE)

        # connect nurbs point with guide world space position
        for i, guide in enumerate(self.guides):
            locator_shapes = guide.getShapes(type=MayaShapes.LOCATOR)
            pm.connectAttr(locator_shapes[0].worldPosition[0],
                           curve_shape.controlPoints[i])

    def _create_guides(self):
        """
        Create guides for as many segments as limb has
        :return:
        :rtype:
        """
        for i in range(self.limb_segments):
            self._create_guide_node(i)
        guides = self.guides
        LOGGER.info('Created {} guides: {}'.format(len(guides), guides))

        if self.limb_segments > 1:
            self._create_guide_curve()

        root_guide = guides[0]
        in_betweens = []
        last_guide = None
        if len(guides) > 1:
            in_betweens = guides[1:-1]
            last_guide = guides[-1]

        # place root guide
        root_position = pm.xform(self.pymel_limb, q=True, ws=True, t=True)
        LOGGER.info('root_position: {}'.format(root_position))
        pm.xform(root_guide, ws=True, t=root_position)

        # get parent_position
        parent = self.pymel_limb.getParent()
        if parent:
            parent_position = pm.xform(parent, q=True, ws=True, t=True)
            LOGGER.info('parent_position: {}'.format(parent_position))
        else:
            parent_position = (0, 0, 0)

        # place last guide
        if last_guide:
            limb_type = self.pymel_limb.otherType.get()
            limb_settings = LimbSettings.get_from_name(limb_type)
            LOGGER.info('limb_settings: {}'.format(limb_settings))

            direction = limb_settings.direction
            length = limb_settings.length

            LOGGER.info('direction: {}'.format(direction))
            LOGGER.info('length: {}'.format(length))
            tip_position = [
                dir_ * length + r_pos for dir_, r_pos in zip(direction,
                                                             root_position)]
            LOGGER.info('tip_position: {}'.format(tip_position))
            pm.xform(last_guide, ws=True, t=tip_position)

            # place in betweens
            for in_between in in_betweens:
                pm.pointConstraint(root_guide, last_guide, in_between)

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

        # If limb_loc is not a root and no root_guides were created
    #    if self.limb_type != 'root' and not self.root_guides:
            # Raise an error concerning missing Root Guides
    #        raise MissingRootGuidesError(
    #            'Root guide does not exist yet, please build it first.')
        self._create_guides()

    def connect(self):
        """
        Connect guides
        :return:
        :rtype:
        """
        self.child_pymel_limb


def rox_guide_creation(self, limb, guide):
    from maya import cmds
    segments_names = []
    # self.limb_segments = int(cmds.getAttr(self.name() + '.segments'))

    if not segments_names:
        segments_names = []

    if self.limb_segments == 1:
        segment = limb
        segments_names.append(segment)

    else:
        for i in range(0, self.limb_segments):
            segment = limb + '_0{}'.format(str(i))
            segments_names.append(segment)

    if len(segments_names) != self.limb_segments:
        raise ValueError('Segments names and number of segments do not '
                         'match')

    first_segment = segments_names[0]
    last_segment = segments_names[-1]

    mid_guides = []

    # set colors for the guides
    for i, segment in enumerate(segments_names):

        if i == 0:
            xforms.matrix_constraint(guide, self.limb_loc)

        if i > 0:
            cmds.parent(segment + SUFFIX_GUIDE, segments_names[0] +
                        SUFFIX_GUIDE)
            if segment != last_segment:
                guide = segment + SUFFIX_GUIDE
                cmds.group(n=guide + SUFFIX_GRP)
                mid_guides.append(guide)
            else:
                if limb == 'arm':
                    pm.xform(last_segment + SUFFIX_GUIDE, t=(20, 0, -80))
                elif limb == 'spine':
                    pm.xform(last_segment + SUFFIX_GUIDE, t=(0, 80, 0))
                elif limb == 'leg':
                    pm.xform(last_segment + SUFFIX_GUIDE, t=(0, -80, 0))
                else:
                    pm.xform(last_segment + SUFFIX_GUIDE, t=(1, 0, 0))

    # put a constraint aim so that every guide points to its child
    for i, segment in enumerate(segments_names):
        if segment != segments_names[-1]:
            cmds.aimConstraint(segments_names[i + 1] + '_loc', segment +
                               SUFFIX_LOC)

    # set the different point constraint values for the segments
    number_of_mid = float(len(mid_guides) + 1)
    percentage = (1 / number_of_mid)

    for i, segment in enumerate(segments_names):
        if segment != last_segment and segment != first_segment:
            value1 = i * percentage
            value2 = 1 - value1

            constrain = pm.pointConstraint(first_segment + SUFFIX_GUIDE,
                                           last_segment + SUFFIX_GUIDE,
                                           segment + '_guide_grp')
            self.add_and_link_limb_loc_attribute(constrain,
                                                 'guide_system_nodes')

            # set the slide attribute
            cmds.addAttr(segment + '_guide', ln='slide', k=True, h=False)
            cmds.addAttr(segment + '_loc', ln='slide', k=True, h=False)
            cmds.connectAttr(segment + '_guide.slide',
                             segment + '_loc.slide')
            multiply = cmds.shadingNode('multiplyDivide', asUtility=True,
                                        name=segment + '_multiply')
            cmds.connectAttr(segment + '_loc.slide',
                             segment + '_multiply.input1X')
            cmds.setAttr(segment + '_multiply.input2X', 0.01)
            add = cmds.shadingNode('plusMinusAverage', asUtility=True,
                                   name=segment + '_add')
            substract = cmds.shadingNode('plusMinusAverage', asUtility=True,
                                         name=segment + '_substract')
            cmds.setAttr(segment + '_substract.operation', 2)
            cmds.connectAttr(segment + '_multiply.output.outputX',
                             segment + '_add.input3D[1].input3Dx')
            cmds.setAttr(segment + '_add.input3D[0].input3Dx', value1)
            cmds.connectAttr(segment + '_add.output3D.output3Dx', segment +
                             '_guide_grp_pointConstraint1.{}_guideW1'
                             .format(last_segment))
            cmds.connectAttr(segment + '_add.output3D.output3Dx',
                             segment + '_substract.input3D[1].input3Dx')
            cmds.setAttr(segment + '_substract.input3D[0].input3Dx', 1)
            cmds.connectAttr(segment + '_substract.output3D.output3Dx',
                             segment + '_guide_grp_pointConstraint1.{}_guideW0'
                             .format(first_segment))

            self.add_and_link_limb_loc_attribute(add, 'guide_system_nodes')
            self.add_and_link_limb_loc_attribute(substract,
                                                 'guide_system_nodes')
            self.add_and_link_limb_loc_attribute(multiply,
                                                 'guide_system_nodes')

            if limb in self.BODY_LIMB_TYPES:
                # set the offset attribute
                pm.addAttr(segment + '_guide', ln='offset', k=True,
                           h=False, dv=0)
                pm.addAttr(segment + '_loc', ln='offset', k=True, h=False)
                cmds.connectAttr(segment + '_guide.offset', segment +
                                 '_loc.offset')
                cmds.connectAttr(segment + '_loc.offset', segment +
                                 '_guide.translateX')

                # lock and hide transforms
                if limb in self.BODY_LIMB_TYPES:
                    for axe in 'xyz':
                        cmds.setAttr(
                            segment + '_guide.t{}'.format(axe), keyable=0,
                            channelBox=0,
                            lock=1)
                    for axe in 'xy':
                        cmds.setAttr(
                            segment + '_guide.r{}'.format(axe), keyable=0,
                            channelBox=0,
                            lock=0)

    if self.limb_segments > 2:
        loc_up = self.create_item('loc_up', core_name=limb, color=18)
        #self.add_and_link_limb_loc_attribute(loc_up, 'guides')
        loc_up = limb + '_up_loc'
        if limb == 'arm':
            pm.xform(loc_up, t=(0, 0, -20))
        else:
            pm.xform(loc_up, t=(0, 0, 20))

        mid_guide = mid_guides[int(len(mid_guides) / 2)]

        for i, guide in enumerate(mid_guides):
            constrain = pm.aimConstraint(loc_up, guide + SUFFIX_GRP)
            self.add_and_link_limb_loc_attribute(constrain,
                                                 'guide_system_nodes')

        # make distance tool between first and last
        first_loc = first_segment + SUFFIX_LOC
        last_loc = last_segment + SUFFIX_LOC
        first_pos = pm.xform(first_loc, ws=True, t=True, query=True)
        last_pos = pm.xform(last_loc, ws=True, t=True, query=True)
        distance = pm.distanceDimension(sp=(first_pos), ep=(last_pos))
        pm.parent(distance, SYSTEM_GRP)
        self.add_and_link_limb_loc_attribute(distance,
                                             'guide_system_nodes')

        # make list of as many vertexes as there is guides
        vertexes = []
        for i in range(self.limb_segments):
            vertex = (0, 0, 0)
            vertexes.append(vertex)

        # make lines in between guides
        curve = cmds.curve(n=limb + '_crv', d=1, p=vertexes)
        curve_bs = cmds.curve(n=limb + '_crv_bs', d=1, p=vertexes)
        cmds.blendShape(curve_bs, curve, n=limb + '_crv_bsNode', at=True, )
        cmds.setAttr('{}_crv_bsNode.{}_crv_bs'.format(limb, limb), 1)
        self.add_and_link_limb_loc_attribute(curve, 'guide_system_nodes')
        self.add_and_link_limb_loc_attribute(curve_bs, 'guide_system_nodes')

        color = 1
        shapes = cmds.listRelatives(curve, allDescendents=True)
        curve_shape = shapes[0]
        self.override_color(curve_shape, color)
        cmds.setAttr('{}.overrideDisplayType'.format(curve_shape), 2)
        cmds.rename(curve_shape, [limb + '_crvShape'])

        bs_shapes = cmds.listRelatives(curve_bs, allDescendents=True)
        bs_curve_shape = bs_shapes[0]
        self.override_color(bs_curve_shape, color)
        cmds.setAttr('{}.overrideDisplayType'.format(bs_curve_shape), 2)
        cmds.rename(bs_curve_shape, [limb + '_crv_bsShape'])

        cmds.parent(curve, curve_bs, SYSTEM_GRP)
        cmds.parent(loc_up, first_segment + SUFFIX_GUIDE)

        # connect lines to locs
        control_guides = segments_names

        for axe in 'XYZ':
            for n, guide in enumerate(control_guides):
                cmds.connectAttr(
                    '{}_loc_xShape.worldPosition[0].worldPosition{}'.format(
                        guide, axe),
                    '{}_crv_bsShape.controlPoints[{}].{}Value'.format(
                        limb, n, axe.lower()))

        # make lines in between middle guide and loc_up
        curve = cmds.curve(
            n=mid_guide + '_poleVector', d=1, p=[(0, 0, 0), (0, 1, 0)])
        # limb_loc.add_and_link_limb_loc_attribute(
        #     curve, 'guide_system_nodes')
        shapes = cmds.listRelatives(curve, allDescendents=True)
        cmds.setAttr('{}.overrideDisplayType'.format(shapes[0]), 2)
        cmds.rename(shapes[0], [mid_guide + '_poleVectorShape'])
        self.override_color(shape=mid_guide + '_poleVectorShape', color=1)
        self.add_and_link_limb_loc_attribute(curve, 'guide_system_nodes')
        cmds.parent(curve, SYSTEM_GRP)

        # list of locators which should act on the elbow/knee curve
        control_locs = (
            mid_guide.replace('_guide', '_loc_x'),
            limb + '_up_loc'
        )
        for axe in 'XYZ':
            for n, loc in enumerate(control_locs):
                cmds.connectAttr(
                    '{}Shape.worldPosition[0].worldPosition{}'.format(
                        loc, axe),
                    '{}_poleVectorShape.controlPoints[{}].{}Value'.format(
                        mid_guide, n, axe.lower()))

    # rebuild
    if cmds.objExists(limb + '*_tmp'):
        old_locs = cmds.ls(limb + '*_loc_tmp')
        LOGGER.info('old locs are{}'.format(old_locs))
        new_guides = cmds.ls(limb + '*_guide')
        LOGGER.info('guides are{}'.format(new_guides))

        for i, old_loc in enumerate(old_locs):
            new_guide = new_guides[i]
            if old_loc != old_locs[0] and old_loc != old_locs[-1] :
                slide = pm.getAttr(old_loc + '.slide')
                pm.setAttr(new_guide + '.slide', slide)
                offset = pm.getAttr(old_loc + '.offset')
                pm.setAttr(new_guide + '.offset', offset)
            else:
                old_loc_pos = pm.xform(old_loc, t=True, ws= True, query=True)
                LOGGER.info('old loc is{}'.format(old_loc))
                LOGGER.info('old pos is{}'.format(old_loc_pos))
                pm.xform(new_guide, t=old_loc_pos)

        #old_locup = cmds.ls(limb + '*up_loc_tmp')
        #new_locup = cmds.ls(limb + '*up_loc')
        #old_locup_pos = cmds.xform(old_locup, t=True, query=True)
        #cmds.xform(new_locup, t=old_locup_pos)

        # delete tmp objects
        cmds.delete(limb + '*_tmp')

