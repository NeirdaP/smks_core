# import maya.cmds as cmds
import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.utils.maya import display
from smks_core.utils.maya import xforms
from smks_core.rigging import create
from smks_core.rigging import DEFAULT_AIM_AXIS
from ._abstract_builder import AbstractBuilder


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


class MissingRootGuidesError(Exception):
    def __init__(self, message):
        super(MissingRootGuidesError, self).__init__(message)


class ExistingGuidesError(Exception):
    def __init__(self, message):
        super(ExistingGuidesError, self).__init__(message)


class GuideBuilder(AbstractBuilder):
    def __init__(self, limb_loc):
        super(GuideBuilder, self).__init__(limb_loc)
        self.root_guides = self.root.guides.get()
        self.guides = self.limb_loc.guides.get()
        self._frame_size = 180

    @property
    def frame_size(self):
        return self._frame_size

    @frame_size.setter
    def frame_size(self, value):
        min_value = 0.01
        if value > min_value:
            raise ValueError(
                'frame_size can not be inferior to min_value {}'.format(
                    min_value))
        self._frame_size = value

    def delete(self):
        """
        Delete every guide connected to limb_loc.guides attribute
        :return:
        :rtype:
        """
        guide_nodes = self.guides
        pm.delete(guide_nodes)

    def _create_base_groups(self):
        # for name in BASE_GROUPS:
        #     self.create_group(name)
        self.guides_grp = create.group(
            'guides', naming_convention=self.naming_convention)

    def _create_size_frame(self):
        size_frame = create.frame(
            core_name='size',
            naming_convention=self.naming_convention,
            parent=self.guides_grp,
            side=self.side_name,
            scale=[self.frame_size, ] * 3,
        )
        display.set_color(size_frame, 'green')

    def create_item(
            self, item_type, core_name,
            radius=1.6,
            # color=23
    ):
        """
        Create an item that is sub part of a guide
        :param item_type: type of item to be created
        :type item_type: str, unicode
        :param core_name: limb specific name
        :type core_name: str, unicode
        :param radius:
        :type radius:
        :return:
        :rtype:
        """
        # if not isinstance(color, string_types):
        #     raise TypeError('Expected a color of type string, got {}'.format(
        #         type(color)))
        new_item_name = self.naming_convention.get_name(
            core_name=core_name, item_type=item_type, side=self.get_side_name())
        new_item = None
        if item_type == 'guide':
            new_item, nurbs_sphere_node = pm.sphere(
                n=new_item_name, radius=radius)

        elif item_type == 'locator':
            new_item = create.axes_locator(
                core_name=core_name, scale=[radius, ] * 3)
            # cmds.scale([radius, radius, radius)
            # loc = core_name + SUFFIX_LOC
            new_item.tx.set(keyable=False, channelBox=False, lock=True)
            new_item.ty.set(keyable=False, channelBox=False, lock=True)
            new_item.tz.set(keyable=False, channelBox=False, lock=True)
            # for axe in 'xyz':
            #     cmds.setAttr(
            #         new_item + '.t{}'.format(axe), keyable=0, channelBox=0,
            #         lock=1)

        elif item_type == 'loc_up':
            new_item = create.locator(core_name=core_name + '_up',
                                      side=self.side_name,
                                      scale=[2, ] * 3)
            # new_item.s.set(2, 2, 2)
            LOGGER.info('new_item.getShape(): {} (type: {})'.format(
                new_item.getShape(), type(new_item.getShape())))
            display.set_color(new_item, color)
            # new_item.override_color(shape=new_item.getShape(), color=color)

        elif item_type == 'frame':
            new_item = create.frame(
                core_name=core_name,
                scale=[180, ] * 3,
                shape_direction=DEFAULT_AIM_AXIS
            )
            # new_item.s.set(180, 180, 180)
            # new_item.t.set(-90, 90, 0)
            # cmds.move(0, 0, 0, new_item + '.scalePivot',
            #           new_item + '.rotatePivot')
            # pm.makeIdentity(new_item, apply=True, translate=True, scale=True)
        return new_item

    def _create_guide_node(self, i):
        """
        Create a single guide node
        Return an appropriate name for specific guide_node, base on the
        current segment value (i) and the total amount of segments the limb has.
        :return:
        :rtype:
        """
        if i == 0:
            color = 'green'
        elif i == self.limb_segments - 1:
            color = 'yellow'
        else:
            color = 'light blue'

        # Create Guide node
        # guide = self.create_guide(segment, color)
        guide = create.guide(
            # matrix=,
            core_name=self.limb_name,
            naming_convention=self.naming_convention,
            parent=self.guides_grp,
            side=self.side_name,
            extra_part=str(i + 1) if self.limb_segments > 1 else '',
            scale=[1, ] * 3,
        )
        guide.addAttr('limb_loc', attributeType='bool')
        # Connect new guide to limb_loc specific attribute
        # self.add_and_link_limb_loc_attribute(guide, 'guide_system_nodes')
        self.limb_loc.add_guide(guide.limb_loc)
        display.set_color(guide, color)

    def _create_guides(self):
        """
        Create guides for as many segments as limb has
        :return:
        :rtype:
        """
        for i in range(self.limb_segments):
            self._create_guide_node(i)

    def create(self, rebuild=False):
        """
        Create one or more guides from limb_loc stored data
        """

        # Check if some guides connected to limb_loc already exist
        if self.guides:
            # if rebuild mode is True
            if rebuild:
                # delete guides
                self.delete()

        # Check if some guides connected to limb_loc already exist
        if self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingGuidesError(
                'Some guides already exist for Limb {}'.format(self.limb_name))

        # If limb_loc is not a root and no root_guides were created
        if self.limb_type != 'root' and not self.root_guides:
            # Raise an error concerning missing Root Guides
            raise MissingRootGuidesError(
                'Root guide does not exist yet, please build it first.')
        elif self.limb_type == 'root':
            # Create base groups
            self._create_base_groups()
            # Create Size Frame
            self._create_size_frame()

        self._create_guides()
        return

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

def unbuild_guides(self):
    limb = self
    system_nodes = pm.listConnections('{}.guide_system_nodes'.format(limb))
    LOGGER.info('system nodes are : {}'.format(system_nodes))
    guides = cmds.listConnections('{}.guides'.format(limb))
    LOGGER.info('guides are : {}'.format(guides))

    limb_grp = pm.group(n=limb + '_grp_tmp')
    pm.parent(limb_grp, GUIDES_GRP)

    for i, guide in enumerate(guides):
        pm.rename(guide, guide + '_tmp')
        grp = pm.group(guide + '_tmp', n=guide + '_grp_tmp', em=False)
        pm.parent(grp, limb_grp)

    pm.delete(system_nodes)
    self.reset_multiattr('guides')
    self.reset_multiattr('guide_system_nodes')

    self.build_guides()


def delete_limb_guide(self):
    limb = self
    system_nodes = pm.listConnections('{}.guide_system_nodes'.format(limb))
    guides = pm.listConnections('{}.guides'.format(limb))
    tmp = cmds.ls(limb + '*_tmp')
    pm.delete(system_nodes, guides, tmp)
    self.reset_multiattr('guides')
    self.reset_multiattr('guide_system_nodes')