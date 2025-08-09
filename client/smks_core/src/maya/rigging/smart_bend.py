import pymel.core as pm

from smks_core.src.maya.bounding_boxes import (get_dimensions,
                                               get_items_bounding_box)
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.nodes.deformers.add import add_non_linear
from smks_core.src.maya.nodes.deformers.non_linears.get import (
    get_deformer_from_handle)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.constants import PM_TRANSFORM_TYPES


class RigBend(object):

    def __init__(self, geometries, ref_transform, base_name='bendable'):
        super().__init__()
        self.geometries = geometries
        self.ref_transform = ref_transform
        self.base_name = base_name
        self._anim = None

        self.dimensions = get_dimensions(self.geometries)
        self.bbox = get_items_bounding_box(self.geometries)

        if self.ref_transform:
            self.world_position = pm.xform(self.ref_transform, q=True, ws=True, t=True)

        # Items to be created
        self.joint = None
        self.bend = None
        self.bend_handle = None
        self.remote_controller = None
        # optional
        self.anim_null = None

    @property
    def anim(self):
        return self._anim

    @anim.setter
    def anim(self, anim_transform):
        assert isinstance(anim_transform, PM_TRANSFORM_TYPES), (
            f'Expected an anim_transform of type {PM_TRANSFORM_TYPES}, got: {anim_transform} of '
            f'type: {type(anim_transform)}.')
        self._anim = anim_transform

    def _create_teeth_controller(self, base_name, position):
        controller, node = pm.circle(nr=(0, 1, 0),
                                     radius=max(self.dimensions[:2]) * .6,
                                     centerZ=self.dimensions[2] * -.8,
                                     sections=32,
                                     n=f'{base_name}_anim')
        controller_shape = pm.listRelatives(controller, fullPath=True)[0]
        front_cv = f'{controller_shape}.cv[17]'

        world_cv_position = pm.xform(front_cv, q=True, ws=True, t=True)

        sign_dict = {'High': 1, 'Low': -1}
        position_sign = sign_dict.get(position, 1)

        offset = self.dimensions[1] * position_sign * .5

        new_world_cv_position = (world_cv_position[0],
                                 world_cv_position[1] + offset,
                                 world_cv_position[2])
        pm.xform(front_cv, ws=True, t=new_world_cv_position)
        return controller

    def _get_position(self):
        position = ''
        position_dict = {'high': 'High',
                         'upper': 'High',
                         'up': 'High',
                         'low': 'Low',
                         'lower': 'Low',
                         'down': 'Low'}
        for mesh in self.geometries:
            for particle in list(position_dict.keys()):
                for part in (particle, particle.capitalize()):
                    if part in mesh:
                        position = position_dict.get(particle)
        return position

    def run(self, remote=False):
        geometries = self.geometries
        assert geometries, f'Expected geometries, got: {geometries}.'

        orient = {'v': [0, 0, 90], 'h': [0, 90, 90]}
        position = self._get_position()
        position_name = f'{self.base_name}{position}'

        anim = self.anim

        if anim is None:
            anim = self._create_teeth_controller(position_name, position)
            self.anim_null = add_null(anim)
            self.joint = pm.joint(n='_'.join([position_name, 'skin']))

        for direction in 'vh':
            if position == 'High':
                height = self.bbox[1]
            elif position == 'Low':
                height = self.bbox[4]
            else:
                height = self.bbox[1] + (self.dimensions[1] * 0.5)

            short_bend_name = '_'.join([direction, 'bend'])
            bend_name = '_'.join([position_name, short_bend_name])
            self.bend_handle = add_non_linear(geometries,
                                              deformer_type=MayaDgType.BEND,
                                              name=bend_name,
                                              controller=anim,
                                              custom_name=short_bend_name,
                                              remove_list=['r', 'l', 'High' 'Low'])
            self.bend = get_deformer_from_handle(self.bend_handle)
            bend_position = pm.xform(self.bend_handle, q=True, ws=True, t=True)
            bend_position = (bend_position[0], height, self.bbox[5])
            if self.ref_transform:
                bend_position = pm.xform(self.ref_transform, q=True, ws=True, t=True)
                bend_orientation = pm.xform(self.ref_transform, q=True, ws=True, ro=True)

            for item in [_ for _ in (self.bend_handle, self.anim_null) if _]:
                pm.xform(item, ws=True, t=bend_position)
                pm.xform(item, ws=True, ro=bend_orientation)

            pm.parent(self.bend_handle, anim)
            pm.setAttr(f'{self.bend_handle}.r', *orient.get(direction))
        if remote:
            self.remote()

    def remote(self):
        self.remote_controller, remote_node = pm.circle(n=f'{self.base_name}_remote_anim')
        remote_null = add_null(self.remote_controller)

        if self.ref_transform:
            ref_matrix = pm.xform(
                self.ref_transform, q=True, ws=True, matrix=True)
            pm.xform(self.remote_controller, ws=True, matrix=ref_matrix)
        pm.connectAttr(self.ref_transform.translateY, self.bend.curvature)
