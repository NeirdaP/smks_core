from smks_core.utils.python import logging_tools
import maya.cmds as mc
from . import deformers, rig_tools
from ..utils.maya import bounding_boxes, deformers as maya_deformers

SPACE = ' ' * 4


class RigBend(object):

    def __init__(
            self, geometries, ref_transform, base_name='bendable',
            remote=False):
        super(RigBend, self).__init__()
        self.geometries = geometries
        self.ref_transform = ref_transform
        self.base_name = base_name

        self.dimensions = bounding_boxes.get_dimensions(self.geometries)
        self.bbox = bounding_boxes.get_items_bounding_box(self.geometries)

        if self.ref_transform:
            self.world_position = mc.xform(
                self.ref_transform, q=True, ws=True, t=True)

        LOGGER.debug('self.bbox[1]: {}'.format(self.bbox[1]))

        LOGGER.debug('self.geometries: {}'.format(self.geometries))
        LOGGER.debug('self.dimensions: {}'.format(self.dimensions))
        LOGGER.debug('self.dimensions.x: {}'.format(self.dimensions[0]))
        LOGGER.debug('self.dimensions.y: {}'.format(self.dimensions[1]))
        LOGGER.debug('self.dimensions.z: {}'.format(self.dimensions[2]))

        self.run()
        if remote:
            LOGGER.debug('remote: {}'.format(remote))
            self.remote()

    def _create_teeth_controller(self, base_name, position):
        controller, node = mc.circle(
            nr=(0, 1, 0),
            radius=max(self.dimensions[:2]) * .6,
            centerZ=self.dimensions[2] * -.8,
            sections=32,
            n='_'.join([base_name, 'anim']))
        controller_shape = mc.listRelatives(controller, fullPath=True)[0]
        LOGGER.debug('controller_shape: {}'.format(controller_shape))
        front_cv = '{}.cv[17]'.format(controller_shape)
        LOGGER.debug('front_cv: {}'.format(front_cv))

        world_cv_position = mc.xform(front_cv, q=True, ws=True, t=True)
        LOGGER.debug('world_cv_position: {}'.format(world_cv_position))

        sign_dict = {'High': 1, 'Low': -1}
        position_sign = sign_dict.get(position, 1)
        LOGGER.debug('position_sign: {}'.format(position_sign))

        offset = self.dimensions[1] * position_sign * .5
        LOGGER.debug('offset: {}'.format(offset))

        new_world_cv_position = (
            world_cv_position[0],
            world_cv_position[1] + offset,
            world_cv_position[2])
        LOGGER.debug('new_world_cv_position: {}'.format(
            new_world_cv_position))
        mc.xform(front_cv, ws=True, t=new_world_cv_position)
        return controller

    def _get_position(self):
        position = ''
        position_dict = {
            'high': 'High',
            'upper': 'High',
            'up': 'High',
            'low': 'Low',
            'lower': 'Low',
            'down': 'Low'
        }
        for mesh in self.geometries:
            for particle in position_dict.keys():
                for part in (particle, particle.capitalize()):
                    if part in mesh:
                        LOGGER.debug(
                            '{}position is now: {}'.format(SPACE, position))
                        position = position_dict.get(particle)
        LOGGER.debug('position: {}'.format(position))
        # if not position:
        #     raise RuntimeError('Unable to get position.')
        return position

    def run(self):

        orient = {
            'v': [0, 0, 90],
            'h': [0, 90, 90],
        }

        position = self._get_position()
        LOGGER.debug('position: {}'.format(position))

        position_name = '{}{}'.format(self.base_name, position)
        LOGGER.debug('position_name: {}'.format(position_name))
        # controller, node = mc.circle(
        #     nr=(0, 1, 0),
        #     radius=max(self.dimensions[:2]) * .6,
        #     centerZ=self.dimensions[2] * -.8,
        #     sections=32,
        #     n='_'.join([base_name, 'anim']))
        controller = self._create_teeth_controller(position_name, position)
        self.joint = mc.joint(n='_'.join([position_name, 'skin']))

        anim_null, controller = rig_tools.add_null(controller)
        LOGGER.debug('controller: {}'.format(controller))
        LOGGER.debug('anim_null: {}'.format(anim_null))

        LOGGER.debug('Creating bend for each direction...')
        for direction in 'vh':
            LOGGER.debug('{}- direction: {}'.format(SPACE, direction))

            if position == 'High':
                height = self.bbox[1]
            elif position == 'Low':
                height = self.bbox[4]
            else:
                height = self.bbox[1] + (self.dimensions[1] * 0.5)
            LOGGER.debug('{}height: {}'.format(SPACE, height))

            short_bend_name = '_'.join([direction, 'bend'])
            bend_name = '_'.join([position_name, short_bend_name])
            LOGGER.debug('{}bend_name: {}'.format(SPACE, bend_name))
            self.bend_handle = deformers.add_nonLinear(
                self.geometries,
                deformer_type='bend',
                name=bend_name,
                controller=controller,
                custom_name=short_bend_name,
                remove_list=['r', 'l', 'High' 'Low'])
            LOGGER.debug('{}bend_handle: {}'.format(SPACE, self.bend_handle))
            self.bend = maya_deformers.get_deformer_from_handle(
                self.bend_handle)
            LOGGER.debug('{}bend: {}'.format(SPACE, self.bend))
            bend_position = mc.xform(self.bend_handle, q=True, ws=True, t=True)
            bend_position = (bend_position[0], height, self.bbox[5])
            if self.ref_transform:
                bend_position = mc.xform(
                    self.ref_transform, q=True, ws=True, t=True)
                bend_orientation = mc.xform(
                    self.ref_transform, q=True, ws=True, ro=True)

            for item in (self.bend_handle, anim_null):
                mc.xform(item, ws=True, t=bend_position)
                mc.xform(item, ws=True, ro=bend_orientation)

            mc.parent(self.bend_handle, controller)
            mc.setAttr(
                '.'.join([self.bend_handle, 'r']), *orient.get(direction))

    def remote(self):
        self.remote_controller, remote_node = mc.circle(
            n='{}_remote_anim'.format(self.base_name))
        remote_null, self.remote_controller = rig_tools.add_null(
            self.remote_controller)

        if self.ref_transform:
            ref_matrix = mc.xform(
                self.ref_transform, q=True, ws=True, matrix=True)
            mc.xform(self.remote_controller, ws=True, matrix=ref_matrix)
        mc.connectAttr(
            '{}.translateY'.format(self.ref_transform),
            '{}.curvature'.format(self.bend))
