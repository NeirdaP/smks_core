# --- Standard Library ---
from typing import List, Union

# --- Maya-Specific ---
import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.exceptions import RigModeError
# --- Maya-Agnostic Modules ---
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.connections import (
    connect_attributes)
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.python.maths.constants import AXES
from smks_core.src.python.maths.vectors.data_formats import Vector3

# --- Shared Maya Modules ---
from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset

from smks_core.src.maya.nodes.xforms.cmds import (get_world_matrix,
                                                  get_world_position)
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.maya.nodes.xforms.pymel import (set_limits,
                                                   get_distance_between_items)

from smks_core.src.maya.nodes.dg.enums import MayaDgType

# --- PyMonk Maya ---
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.src.python.maths.vectors.utils import vectors_are_perpendicular


class FkStretchRigBuilder(SkinRigBuilder):
    """
    Fk Stretch Rig builder that creates a tip controller at the tip of the
    last children in the chain
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.STRETCH_AMOUNT,
                                      LimbAttribute.VOLUME_PRESERVATION_AMOUNT,
                                      LimbAttribute.STRETCH_SKIN})

    # region Properties
    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return self.limb.stretch_amount_attr

    @property
    def stretch_skin(self):
        return self.limb.stretch_skin
    # endregion

    # region Public Methods
    def build(self):
        self._pre_build()

        self._check_limb_geometries()

        first_skin_joint = self.effective_skin_joints[0]
        last_skin_joint = self.effective_skin_joints[-1]
        first_anim = self.fk_anims[0]

        orig_null, connected_skin_null = self._get_orig_and_connected_nulls(
                first_skin_joint, i=0)

        self._constrain_transforms(first_anim, first_skin_joint)

        stretch_joint = self._create_stretch_joint(
                source_joint=first_skin_joint, parent=first_skin_joint)

        default_length = self._get_default_length()

        self._initialize_limb_system_grp()

        self._initialize_attribute(LimbAttribute.STRETCH_AMOUNT)
        self._initialize_attribute(LimbAttribute.VOLUME_PRESERVATION_AMOUNT)

        matrix = get_matrix_from_position(
                position=get_world_position(self.tip_guide_name),
                base_matrix=get_world_matrix(str(first_skin_joint)))
        rotate_order = get_transform_rotate_order(last_skin_joint)
        last_anim = self.fk_anims[-1]

        LOGGER.info(f'first_anim: {first_anim}')
        LOGGER.info(f'last_anim: {last_anim}')

        stretch_null = self._create_null('stretch',
                                         parent=last_anim,
                                         matrix=matrix,
                                         rotate_order=rotate_order)

        radius = last_skin_joint.radius.get() * .2
        scale = Vector3(*(radius, ) * 3)
        stretch_anim = self._create_stretch_anim(matrix=matrix,
                                                 rotate_order=rotate_order,
                                                 scale=scale,
                                                 parent=stretch_null)

        anim_vol_pres_attr = self._add_volume_preservation_attr(stretch_anim)
        connect_attributes(anim_vol_pres_attr, self.limb.mass_comp_amount_attr)

        main_translate_attr = self._get_main_translate_attr(stretch_anim)

        global_scaled_length_attr = self._get_mult_double_attr(
            default_length, self.root.global_scale_attr)
        system_default_length_attr = self._get_system_default_length_attr(
                default_length)

        current_length_attr = self._get_add_double_attr(
                system_default_length_attr, main_translate_attr)
        LOGGER.info(f'current_length_attr: {current_length_attr}')
        LOGGER.info(f'current_length_attr.get(): {current_length_attr.get()}')
        connect_attributes(global_scaled_length_attr,
                           system_default_length_attr)

        system_current_length_attr = self._get_system_current_length_attr(
                default_length)

        connect_attributes(current_length_attr, system_current_length_attr)

        system_stretch_ratio_attr = self._get_system_stretch_ratio_attr(
            system_current_length_attr, system_default_length_attr)

        system_volume_preservation_attr = (
            self._get_system_volume_preservation_attr(
                    system_stretch_ratio_attr))

        optional_stretch_ratio_attr = self._get_optional_stretch_ratio_attr(
            system_stretch_ratio_attr, blender=self.default_stretch_blender)
        optional_volume_preservation_attr = self._get_optional_mass_comp_attr(
            system_volume_preservation_attr)

        # TODO - Implement for several joints instead of first_skin_joint only?
        self._connect_stretch_and_squash_attrs(
            optional_stretch_ratio_attr, optional_volume_preservation_attr,
            first_anim, stretch_joint)

        aim_min_t = default_length * -0.8  # aim min translate value (squash)
        aim_max_t = default_length * .8  # aim max translate value (stretch)
        min_t = -5  # up or third vector min translate value
        max_t = 5  # up or third vector max translate value
        up_min_r = -20  # up vector min rotate value
        up_max_r = 20  # up vector max rotate value
        third_min_r = 20  # third vector min rotate value
        third_max_r = -20  # third vector max rotate value
        self._connect_rotation_attrs(stretch_anim, stretch_joint,
                                     min_t, max_t,
                                     up_min_r, up_max_r,
                                     third_min_r, third_max_r)
        self._limit_stretch_anim_translates(stretch_anim, aim_min_t, aim_max_t,
                                            min_t, max_t)
        self._lock_rotates_and_scales(stretch_anim)

        self._create_or_update_limb_anim_set((LimbAttribute.FK_ANIMS, ))

        if self.skin_joints:
            self._create_children_anims_anchor()

        if self.limb_geometries:
            self.auto_skin()

        self._post_build()
    # endregion

    # region Private Methods
    @staticmethod
    def _get_xform_attribute_lock_settings(stretch_anim):
        to_lock = []
        for axis in AXES:
            for channel in 'rs':
                to_lock.append(pm.PyNode(f'{stretch_anim}.{channel}{axis}'))
        return to_lock

    @staticmethod
    def _add_volume_preservation_attr(stretch_anim):
        model_attr = LimbAttribute.VOLUME_PRESERVATION_AMOUNT
        model_attr.dv = 1  # override mass comp default value to 1
        return add_model_attribute(f'{stretch_anim}', model_attr)

    def _get_default_length(self):
        """
        Calculate default length from first skin_joint to system_tip_joint
        """
        default_length = get_distance_between_items(
                self.effective_skin_joints[0], self.tip_guide)
        LOGGER.info(f'default_length: {default_length}')
        if default_length < 0.001:
            raise ValueError(f'Expected a positive default length, got: '
                             f'{default_length}')
        return default_length

    def _create_stretch_anim(self,
                             matrix: List[float],
                             rotate_order: RotateOrder,
                             scale: Vector3,
                             parent: Transform=None):
        stretch_cancel_null = self._create_null('stretch_cancel',
                                                parent=parent,
                                                matrix=matrix,
                                                rotate_order=rotate_order)
        stretch_anim = self._create_anim('stretch',
                                         shape_direction=self.limb.aim_vector,
                                         shape_preset=ShapePreset.ARROW,
                                         scale=scale,
                                         color=self.limb.switch_color,
                                         parent=stretch_cancel_null,
                                         matrix=matrix,
                                         rotate_order=rotate_order)
        neg_translate_attr = self._get_mult_double3_attr(stretch_anim.t,
                                                         (0, 0, 0),
                                                         # (-1, -1, -1),
                                                         extra_part='cancel')
        pm.connectAttr(neg_translate_attr, stretch_cancel_null.t)

        return stretch_anim

    def _get_xform_attribute_settings(self, aim_min_t, aim_max_t,
                                      min_t, max_t):
        """
        Args:
            aim_min_t:
            aim_max_t:
            min_t:
            max_t:

        Returns:
            List of (min, max) tuples, representing limit ranges for each 3d
            axes (x, y and z).
        """
        axis_limits = {self.abs_aim_axis_name  : (aim_min_t, aim_max_t),
                       self.abs_up_axis_name   : (min_t, max_t),
                       self.abs_third_axis_name: (min_t, max_t)}
        try:
            return [axis_limits[axis] for axis in AXES]
        except KeyError as e:
            raise ValueError(f"Unexpected axis: {e.args[0]}")

    def _limit_stretch_anim_translates(self, stretch_anim,
                                       aim_min_t, aim_max_t,
                                       min_t, max_t):
        settings = self._get_xform_attribute_settings(aim_min_t, aim_max_t,
                                                      min_t, max_t)
        set_limits(stretch_anim, 't', settings)

    def _lock_rotates_and_scales(self, stretch_anim):
        to_lock = self._get_xform_attribute_lock_settings(stretch_anim)
        for attr_to_lock in to_lock:
            attr_to_lock.set(lock=True)

    def _connect_stretch_and_squash_attrs(self, optional_stretch_ratio_attr,
                                          optional_mass_comp_attr, anim,
                                          joint):
        md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                               extra_part='scale')
        for axis in AXES:
            # source = self._get_mass_comp_source_attr(
            #     axis, optional_stretch_ratio_attr, optional_mass_comp_attr)
            source = optional_mass_comp_attr
            if axis == self.limb.abs_aim_axis_name:
                source = optional_stretch_ratio_attr
            # destination = self._get_mass_comp_destination_attr(item, axis)
            destination = f'{md}.i2{axis}'
            pm.connectAttr(source, destination)
        pm.connectAttr(anim.s, md.input1)
        pm.connectAttr(md.outputX, joint.sx,
                       # force=True
                       )
        pm.connectAttr(md.outputY, joint.sy,
#                        force=True
                       )
        pm.connectAttr(md.outputZ, joint.sz,
#                        force=True
                       )

    def _connect_perpendicular_vector(self, anim, joint, t_axis_name,
                                      min_t, max_t, min_r, max_r,
                                      anim_axis_vec, joint_axis_vectors):
        for r, joint_axis in enumerate(joint_axis_vectors):
            r_axis_name: str = AXES[r]
            if r_axis_name == self.abs_aim_axis_name:
                continue

            if vectors_are_perpendicular(anim_axis_vec, joint_axis):
                LOGGER.info(f'{anim_axis_vec} and {joint_axis} are '
                            f'perpendicular')
                t_to_r_attr = self._get_remap_attr(
                        input_attr=f'{anim}.t{t_axis_name}', in_min=min_t,
                        in_max=max_t, out_min=min_r, out_max=max_r,
                        extra_part=f't{t_axis_name}_to_r{r_axis_name}')
                LOGGER.info(f't_to_r_attr: {t_to_r_attr}')

                connect_attributes(t_to_r_attr, f'{joint}.r{r_axis_name}')
                return

    def _connect_rotation_attrs(self, anim, joint,
                                min_t, max_t,
                                up_min_r, up_max_r,
                                third_min_r, third_max_r):
        LOGGER.info('Connecting rotation attrs..')
        settings = {self.abs_up_axis_name   : (up_min_r, up_max_r),
                    self.abs_third_axis_name: (third_min_r, third_max_r)}

        anim_matrix = get_world_matrix(str(anim))
        anim_x_vector = anim_matrix[0:3]
        anim_y_vector = anim_matrix[4:7]
        anim_z_vector = anim_matrix[8:11]
        anim_axis_vectors = [anim_x_vector,
                        anim_y_vector,
                        anim_z_vector]

        joint_matrix = get_world_matrix(str(joint))
        joint_x_vector = joint_matrix[0:3]
        joint_y_vector = joint_matrix[4:7]
        joint_z_vector = joint_matrix[8:11]
        joint_axis_vectors = [joint_x_vector,
                        joint_y_vector,
                        joint_z_vector]

        for i, axis_name in enumerate(AXES):
            LOGGER.info(f'axis_name: {axis_name}')

            rotation_range = settings.get(axis_name)
            if rotation_range is None:
                # Connect aim axis rotations
                connect_attributes(f'{anim}.r{axis_name}',
                                   f'{joint}.r{axis_name}')
                continue

            min_r, max_r = rotation_range
            anim_axis_vec = anim_axis_vectors[i]
            LOGGER.info(f'anim_axis_vec: {anim_axis_vec}')
            self._connect_perpendicular_vector(anim, joint, axis_name,
                                               min_t, max_t, min_r, max_r,
                                               anim_axis_vec,
                                               joint_axis_vectors)

    def _add_double_sys_attr(self, *args, **kwargs):
        model_attr = DoubleAttr(*args, **kwargs)
        return add_model_attribute(f'{self.limb_system_grp}', model_attr)

    def _get_system_default_length_attr(self, dv: float=1.0):
        return self._add_double_sys_attr('default_length', dv=dv)

    def _get_system_current_length_attr(self, dv: float=1.0):
        return self._add_double_sys_attr('current_length', dv=dv)

    def _get_system_stretch_ratio_attr(self, current_length_attr,
                                       default_length_attr):
        stretch_ratio_attr = self._get_stretch_ratio_attr(
            current_length_attr, default_length_attr)
        sys_attr = self._add_double_sys_attr('stretch_ratio', dv=1)
        pm.connectAttr(stretch_ratio_attr, sys_attr)
        return sys_attr

    def _get_system_volume_preservation_attr(self, stretch_ratio_attr):
        volume_preservation_attr = self._get_mass_conservation_attr(
            stretch_ratio_attr)
        sys_attr = self._add_double_sys_attr('volume_preservation', dv=1)
        pm.connectAttr(volume_preservation_attr, sys_attr)
        return sys_attr

    def _create_stretch_joint(self, source_joint, parent=None):
        rig_mode = self.limb.rig_mode
        name = 'stretch'
        source_joint_str = str(source_joint)
        matrix = get_world_matrix(source_joint_str)
        rotate_order = get_transform_rotate_order(source_joint_str)
        radius = source_joint.radius.get()

        if rig_mode == RigMode.PARENT_CONSTRAINT:
            parent = self._get_skin_joint_parent(parent)
            stretch_joint = self._create_skin_joint(extra_part=name,
                                                    radius=radius,
                                                    parent=parent,
                                                    matrix=matrix,
                                                    rotate_order=rotate_order,
                                                    inverse_scale=True)
            self.connect_single(stretch_joint, LimbAttribute.STRETCH_SKIN)
        elif rig_mode == RigMode.CONNECTION:
            parent = self._get_remote_skin_joint_parent(parent, i=1)
            stretch_joint = self._create_remote_skin_joint(extra_part=name,
                    radius=radius, parent=parent, matrix=matrix,
                    rotate_order=rotate_order, inverse_scale=True)
        else:
            raise RigModeError(f'Unsupported RigMode: {rig_mode}')
        return stretch_joint

    def _get_main_translate_attr(self, transform: Union[str, Transform]):
        """
        Args:
            transform:

        Returns:
            Given transform's main translate attribute, base on limb's
            aim_vector.
        """
        return pm.PyNode(f'{transform}.t{self.limb.abs_aim_axis_name}')
    # endregion
