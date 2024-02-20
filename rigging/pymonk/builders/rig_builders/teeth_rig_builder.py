import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.deformers import add_non_linear
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.rigging_node_types import RiggingNodeTypes
from smks_core.utils.maya.bounding_boxes import (get_dimensions_from_transforms,
                                                 get_dimensions, )


class TeethRigBuilder(FkRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bend_handle = None

    @property
    def bend_handle(self):
        return self._bend_handle

    @bend_handle.setter
    def bend_handle(self, bend_handle):
        self._bend_handle = bend_handle

    def _create_groups(self):
        self.system_grp = self._create_group('system',
                                             parent=self.global_system_grp)

    def _create_geometry(self):
        """
        Create a system geometry meant to hold the bend deformers.
        :return:
        """
        limb_geometries = self.limb_geometries
        LOGGER.info(f'limb_geometries: {limb_geometries}')
        if limb_geometries:
            dimensions = get_dimensions(tuple(limb_geometries))
        else:
            dimensions = get_dimensions_from_transforms(self.guides)
        name = self._get_name(item_type=RiggingNodeTypes.SYSTEM_MSH,
                              extra_part='')
        transform, node = pm.polyCube(width=dimensions[0],
                                      height=dimensions[1],
                                      depth=dimensions[2],
                                      subdivisionsWidth=8,
                                      name=name)
        self.connect_multi_element(transform, Ae.SYSTEM_NODES)
        return transform

    def _create_bend_system(self):
        """Create a bend system"""
        ref_matrix = pm.xform(self.guides[0], q=True, ws=True, matrix=True)
        ref_position = pm.xform(self.guides[0], q=True, ws=True, t=True)
        self.bend_system_null = self._create_null('bend_system',
                                                  parent=self.system_grp,
                                                  matrix=ref_matrix)
        proxy = self._create_geometry()
        proxy.setParent(self.bend_system_null)
        pm.xform(proxy, ws=True, t=ref_position)
        geometries = list(self.limb_geometries)
        geometries.append(proxy)
        for direction in 'vh':
            bend_name = self._get_name(item_type='bend', extra_part=direction)
            self.bend_handle = add_non_linear(geometries,
                                              deformer_type='bend',
                                              name=bend_name,
                                              controller=self.fk_anims[0],
                                              custom_name=direction,
                                              remove_list=[
                                                  'r', 'l', 'High' 'Low'],
                                              hide=('envelope',
                                                    'lowBound',
                                                    'highBound'))
            self.bend_handle.setParent(self.bend_system_null)
            self.bend_handle.rz.set(90)
            if direction == 'h':
                self.bend_handle.ry.set(90)
            self.connect_multi_element(self.bend_handle, Ae.SYSTEM_NODES)

    def build(self):
        self._pre_build()
        self._init_attributes()
        self._create_groups()
        self._create_skin_joints()
        self._create_anims()
        self._create_bend_system()
        self._create_or_update_limb_anim_set()
        self._disconnect_inverse_scales(self.skin_joints)
        self._post_build()
