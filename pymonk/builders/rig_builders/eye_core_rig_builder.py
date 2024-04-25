import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.display import set_color

from smks_core.maya.rigging.axes import get_closest_axis
from smks_core.maya.rigging.elements import RigElements
from smks_core.maya.rigging.shapes_lib import ShapePresets

from smks_core.maya.xforms import get_lines_intersection_point

from smks_core.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)

from smks_core.python.math_tools import get_distance_between_positions


class EyeCoreRigBuilder(_BaseRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._eye_ray_length = None

    @property
    def eye_ray_length(self):
        return self._eye_ray_length

    @property
    def guide_joint(self):
        return self.guide_joints[0]

    def calculate_eye_ray_length(self):
        eyes_anim = self._get_first_anim_parent()

        kwargs = {'q': True, 'ws': True, 't': True}
        eye_center = pm.xform(self.model, **kwargs)
        eyes_center = pm.xform(eyes_anim, **kwargs)
        eye_tip = pm.xform(self.tip_guide, **kwargs)
        eyes_x_offset = [origin + offset for origin, offset
                         in zip(eyes_center, [1, 0, 0])]
        intersection = get_lines_intersection_point(eye_center, eye_tip,
                                                    eyes_center, eyes_x_offset)
        self._eye_ray_length = get_distance_between_positions(eye_center,
                                                              intersection)

    def _create_skin_system_grp(self):
        self.skin_system_grp = self._create_group('skin_system')
        pm.parent(self.skin_system_grp, self.system_grp)

    def _create_skin_jnt(self):
        self.eye_skin = self._create_node(RigElements.SKIN_JOINT, 'eye')
        pm.parent(self.eye_skin, self.skin_system_grp)

    def _create_aim_anim(self):
        shape_scale = [self.radius, ] * 3
        self.aim_anim = self._create_anim('aim',
                                          shape_preset=ShapePresets.SQUARE,
                                          scale=shape_scale,
                                          shape_direction=self.aim_vector)
        set_color(self.aim_anim, self.color)
        LOGGER.debug(f'self.aim_anim: {self.aim_anim}')

        self.aim_anim_null = self._create_null('aim_anim')
        self.anim_null = self._create_null('anim')
        pm.parent(self.aim_anim, self.aim_anim_null)
        pm.parent(self.aim_anim_null, self.anim_null)
        parent = self._get_first_anim_parent()
        pm.parent(self.anim_null, parent)

        self.guide_joint_matrix = pm.xform(self.guide_joint, ws=True, m=True,
                                           q=True)

        pm.xform(self.anim_null, ws=True, m=self.guide_joint_matrix)
        LOGGER.debug(f'self.aim_anim: {self.aim_anim}')

        self.calculate_eye_ray_length()

        # Place aim_anim_null
        self.aim_anim_null.translate.set([axis * self.eye_ray_length
                                          for axis in self.aim_vector])

    def _create_aim_anim_loc(self):
        """
        Create an aim_anim_loc system to track inherited transformations from
        the eyes_anim controller added to the aim_anim_loc
        """
        eyes_anim = self._get_first_anim_parent()
        eyes_anim_null = eyes_anim.getParent()
        self.aim_anim_loc_null = self._create_null('aim_anim_loc',
                                                   parent=eyes_anim_null)
        self.aim_anim_loc = self._create_locator('aim_anim',
                                                 parent=self.aim_anim_loc_null)

        matrix = pm.xform(self.aim_anim, q=True, ws=True, matrix=True)
        pm.xform(self.aim_anim_loc_null, ws=True, m=matrix)

        LOGGER.debug(f'self.aim_anim_loc_null: {self.aim_anim_loc_null}')
        LOGGER.debug(f'self.aim_anim_loc: {self.aim_anim_loc}')

        pm.parentConstraint(self.aim_anim, self.aim_anim_loc)

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.system_grp)

    def _create_aim_loc(self):
        self.aim_loc = self._create_locator('eye_aim')
        LOGGER.debug(f'self.aim_loc: {self.aim_loc}')

        offset = (0, ) * 3

        self.aim_loc_null = self._create_null('aim_loc')

        pm.parent(self.aim_loc, self.aim_loc_null)
        pm.parent(self.aim_loc_null, self.aim_system_grp)

        old_offset = [a + b * self.radius
                      for a, b in zip(offset, self.aim_vector)]
        LOGGER.info(f'Comparing old offset: {old_offset}')

        LOGGER.info(f'Multiplying self.eye_ray_length with self.aim_vector '
                    f'components...')
        LOGGER.info(f'self.eye_ray_length: {self.eye_ray_length}')
        LOGGER.info(f'self.aim_vector: {self.aim_vector}')
        offset = [_ * self.eye_ray_length for _ in self.aim_vector]
        LOGGER.info(f'Comparing new offset: {offset}')

        pm.move(*offset, self.aim_loc_null, objectSpace=True, relative=True)
        pm.connectAttr(self.aim_anim_loc.t, self.aim_loc.t)
        pm.connectAttr(self.aim_anim_null.t, self.aim_loc_null.t)

    def _create_up_loc(self):
        self.up_loc = self._create_locator('eye_up')
        pm.parent(self.up_loc, self.aim_system_grp)

        offset = (0, ) * 3
        up_axis = get_closest_axis(self.model, ignore_axis=self.aim_vector,
                                        target_world_axis=self.up_vector)

        offset = [a + b * self.radius for a, b in zip(offset, up_axis)]
        pm.move(*offset, self.up_loc, objectSpace=True, relative=True)

    def _connect_aim_system(self):
        LOGGER.debug(f'self.aim_loc: {self.aim_loc}')
        LOGGER.debug(f'self.eye_skin: {self.eye_skin}')
        LOGGER.debug(
            f"pm.aimConstraint('{self.aim_loc}', '{self.eye_skin}', "
            f"aimVector={self.aim_vector}, upVector={self.up_vector}, "
            f"worldUpType='object', worldUpObject='{self.up_loc}')")
        pm.aimConstraint(self.aim_loc, self.eye_skin,
                         aimVector=self.aim_vector,
                         upVector=self.up_vector,
                         worldUpType='object',
                         worldUpObject=self.up_loc)

    def _create_ffd_system(self):
        self.ffd_system_grp = self._create_group('ffd_system')
        self.ffd_null = self._create_null('ffd')
        pm.select(clear=True)
        name = self.naming_convention.get_name(self.label, 'lattice',
                                               side=self.side)
        lattice_nodes = pm.lattice(divisions=(3, ) * 3, ldivisions=(3, ) * 3,
                                   name=name)
        LOGGER.debug(f'lattice_nodes: {lattice_nodes}')
        ffd = lattice_nodes[0]
        LOGGER.debug(f'ffd: {ffd}')
        ffd.outsideLattice.set(1)  # set to all

        self.ffd = lattice_nodes[0]
        LOGGER.debug('self.ffd: {}'.format(self.ffd))
        self.lattice = lattice_nodes[1]
        self.lattice_base = lattice_nodes[2]
        LOGGER.debug(f'self.lattice: {self.lattice}')
        LOGGER.debug(f'self.lattice_base: {self.lattice_base}')
        pm.parent(self.lattice, self.ffd_null)
        pm.parent(self.lattice_base, self.ffd_null)
        pm.parent(self.ffd_null, self.ffd_system_grp)
        pm.parent(self.ffd_system_grp, self.system_grp)

        pm.xform(self.ffd_null, matrix=pm.xform(
            self.guide_joint, q=True, ws=True, matrix=True))
        self.ffd_null.s.set((self.radius * 2, ) * 3)

        self._add_geometries_to_skin_set((self.lattice, ))

    def _add_skin_system(self):
        self._create_skin_system_grp()
        self._create_skin_jnt()

    def _add_aim_system(self):
        self._create_aim_anim()
        self._create_aim_anim_loc()
        self._create_aim_system_grp()
        self._create_aim_loc()
        self._create_up_loc()
        self._connect_aim_system()

    def build(self):
        LOGGER.debug(f'Creating rig base on self.model: {self.model}')
        self._add_skin_system()
        self._add_aim_system()

    def add_ffd(self):
        self._create_ffd_system()

