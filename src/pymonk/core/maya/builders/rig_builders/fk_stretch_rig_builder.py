from typing import List

import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.dag.hierarchy import get_parent
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.pymonk.core.maya.builders.exceptions import (
    NoSkinJointsError)
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_rig_builder import \
    SkinRigBuilder
from smks_core.src.python.maths.constants import AXES
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.pymel import set_limits

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.python.maths.vectors.data_formats import Vector3


class FkStretchRigBuilder(SkinRigBuilder):
    """
    Fk Stretch Rig builder that creates a tip controller at the tip of the
    last children in the chain
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.STRETCH_AMOUNT,
                                      LimbAttribute.MASS_COMP_AMOUNT})

    # region Properties
    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return self.limb.stretch_amount_attr
    # endregion

    # region Public Methods
    def build(self):
        self._pre_build()

        self._check_limb_geometries()

        old_extended_skin_joints = self.limb.extended_skin_joints
        print_list(old_extended_skin_joints, 'old_extended_skin_joints')
        self._create_tip_joint()
        new_extended_skin_joints = self.limb.extended_skin_joints
        print_list(new_extended_skin_joints,
                   'new_extended_skin_joints')

        old_amount = len(old_extended_skin_joints)
        new_amount = len(new_extended_skin_joints)
        if not new_amount == old_amount + 1:
            raise RuntimeError('Expected one more extended_skin_joint '
                               f'than {old_amount}, after '
                               f'tip_joint creation, got: {new_amount}')

        first_skin_joint = self.limb.effective_skin_joints[0]
        first_anim = self.limb.fk_anims[0]

        first_skin_joint_parent = get_parent(str(first_skin_joint))

        self._initialize_limb_system_grp()

        self._initialize_attribute(LimbAttribute.STRETCH_AMOUNT)
        self._initialize_attribute(LimbAttribute.MASS_COMP_AMOUNT)

        extended_skin_joints = self.limb.extended_skin_joints
        amount = len(extended_skin_joints)
        if amount < 2:
            raise ValueError('Expected a least 2 extended_skin_joints to get '
                             f'default length from, got: '
                             f'{extended_skin_joints}')
        length_attr = self._get_length_attr(extended_skin_joints[0],
                                            extended_skin_joints[-1])
        dv = length_attr.get()  # default length value
        if dv < 0.001:
            raise ValueError(f'Expected a positive default length, got: {dv}')
        LOGGER.info(f'length_attr: {length_attr}')
        LOGGER.info(f'length_attr.get(): {length_attr.get()}')
        LOGGER.info(f'dv: {dv}')

        tip_joint = self.tip_joint
        tip_joint_str = str(tip_joint)
        matrix = get_world_matrix(tip_joint_str)
        rotate_order = get_transform_rotate_order(tip_joint_str)
        last_fk_anim = self.limb.fk_anims[-1]

        skin_connected_null = self._create_null(extra_part='skin_connected',
                                               parent=first_skin_joint_parent,
                                               matrix=matrix,
                                               rotate_order=rotate_order)
        stretch_null = self._create_null('stretch',
                                         parent=last_fk_anim,
                                         matrix=matrix,
                                         rotate_order=rotate_order)

        radius = tip_joint.radius.get() * .2
        stretch_anim = self._create_stretch_anim(
                matrix=matrix,
                rotate_order=rotate_order,
                length_value=dv,
                scale=Vector3(*(radius, ) * 3),
                parent=stretch_null)

        self._constraint_stretch_anim(stretch_anim, tip_joint)
        self._connect_stretch_anim(stretch_anim, dv)

        main_translate_attr = self._get_main_translate_attr(stretch_anim)

        system_default_length_attr = self._get_system_default_length_attr(dv)
        current_length_attr = self._get_current_length_attr(
            system_default_length_attr, main_translate_attr)
        global_scaled_length_attr = self._get_mult_double_attr(
            dv, self.root.global_scale_attr)
        LOGGER.info(f'current_length_attr: {current_length_attr}')
        LOGGER.info(f'current_length_attr.get(): {current_length_attr.get()}')
        global_scaled_length_attr.connect(system_default_length_attr)

        system_current_length_attr = self._get_system_current_length_attr(dv)

        current_length_attr.connect(system_current_length_attr)

        system_stretch_ratio_attr = self._get_system_stretch_ratio_attr(
            system_current_length_attr, system_default_length_attr)

        system_volume_preservation_attr = (
            self._get_system_volume_preservation_attr(
                    system_stretch_ratio_attr))

        optional_stretch_ratio_attr = self._get_optional_stretch_ratio_attr(
            system_stretch_ratio_attr, blender=self.default_stretch_blender)
        optional_volume_preservation_attr = self._get_optional_mass_comp_attr(
            system_volume_preservation_attr)

        self._connect_stretch_and_squash_attrs(
            optional_stretch_ratio_attr, optional_volume_preservation_attr,
            first_anim, first_skin_joint)
        self._connect_rotation_attrs(first_anim, skin_connected_null)

        self._create_or_update_limb_anim_set((LimbAttribute.FK_ANIMS, ))

        if self.skin_joints:
            self._create_children_anims_anchor()

        if self.limb_geometries:
            self.auto_skin()

        self._post_build()
    # endregion

    # region Private Methods
    def _get_default_length_attr(self):
        extended_skin_joints = self.limb.extended_skin_joints
        return self._get_length_attr(extended_skin_joints[0],
                                     extended_skin_joints[-1])

    def _get_current_length_attr(self, attr_1, attr_2, extra_part=''):
        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part=extra_part)
        for obj, input_attr in ((attr_1, add.input1), (attr_2, add.input2)):
            if isinstance(obj, pm.Attribute):
                pm.connectAttr(obj, input_attr)
            else:
                add.input1.set(obj)
        return add.output

    def _create_stretch_anim(self,
                             matrix: List[float],
                             rotate_order: RotateOrder,
                             length_value: float,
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

    def _constraint_stretch_anim(self, stretch_anim, joint):
        pm.parentConstraint(stretch_anim, joint)

    def _connect_stretch_anim(self, stretch_anim, length_value):
        settings = []
        to_lock = []
        for axis in AXES:
            for channel in 'rs':
                to_lock.append(pm.PyNode(f'{stretch_anim}.{channel}{axis}'))
            values = (0, 0)
            if axis == self.limb.abs_aim_vector_name:
                values = (length_value * -0.8, length_value * .8)
            else:
                to_lock.append(pm.PyNode(f'{stretch_anim}.t{axis}'))
            settings.append(values)
        set_limits(stretch_anim, 't', settings)
        for attr_to_lock in to_lock:
            attr_to_lock.set(lock=True)

        model_attr = LimbAttribute.MASS_COMP_AMOUNT
        model_attr.dv = 1  # override mass comp default value to 1
        anim_mass_comp_attr = add_model_attribute(f'{stretch_anim}',
                                                  model_attr)
        pm.connectAttr(anim_mass_comp_attr, self.limb.mass_comp_amount_attr)

    def _connect_stretch_and_squash_attrs(self, optional_stretch_ratio_attr,
                                          optional_mass_comp_attr, anim,
                                          joint):
        md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                               extra_part='scale')
        for axis in AXES:
            # source = self._get_mass_comp_source_attr(
            #     axis, optional_stretch_ratio_attr, optional_mass_comp_attr)
            source = optional_mass_comp_attr
            if axis == self.limb.abs_aim_vector_name:
                source = optional_stretch_ratio_attr
            # destination = self._get_mass_comp_destination_attr(item, axis)
            destination = f'{md}.i2{axis}'
            pm.connectAttr(source, destination)
        pm.connectAttr(anim.s, md.input1)
        pm.connectAttr(md.outputX, joint.sx, force=True)
        pm.connectAttr(md.outputY, joint.sy, force=True)
        pm.connectAttr(md.outputZ, joint.sz, force=True)

    def _connect_rotation_attrs(self, anim, joint):
        for axis_name in AXES:
            if axis_name != self.abs_aim_vector_name:

                t_to_r_attr = self._get_remap_attr(
                        input_attr=f'{anim}.t{axis_name}',
                        in_min=-5,
                        in_max=5,
                        out_min=-20,
                        out_max=20,
                        extra_part=axis_name)
                cmds.connectAttr(str(t_to_r_attr), f'{joint}.r{axis_name}')

    def _add_double_sys_attr(self, *args, **kwargs):
        model_attr = DoubleAttr(*args, **kwargs)
        return add_model_attribute(f'{self.limb_system_grp}', model_attr)

    def _get_system_default_length_attr(self, dv=1):
        return self._add_double_sys_attr('default_length', dv=dv)

    def _get_system_current_length_attr(self, dv=1):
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

    def _create_tip_joint(self):
        super()._create_tip_joint()
        pm.parent(self.tip_joint, self.root.skin_grp)

    def _get_main_translate_attr(self, transform):
        for axis in AXES:
            if axis == self.limb.abs_aim_vector_name:
                return pm.PyNode(f'{transform}.t{axis}')

    def _create_children_anims_anchor(self):
        """
        Create a null that follows the last skin joint, so that controllers
        can parent to it and follow the limbs, whether it's in Ik or Fk mode.
        Better to use on limbs without ik-fk switch, but with ik-fk parent.
        """
        if not self.skin_joints:
            raise NoSkinJointsError(f'Expected skin_joints, got: '
                                    f'{self.skin_joints}')
        tip_joint = self.skin_joints[-1]
        # try:
        #     if self.tip_joint:
        #         tip_joint = self.tip_joint
        # except MissingPymelLimbAttributeError as e:
        #     LOGGER.warn(str(e))
        matrix = pm.xform(tip_joint, q=True, ws=True, matrix=True)
        children_anims_anchor = self._create_null(
            LimbAttribute.CHILDREN_ANIMS_ANCHOR,
            parent=self.root.last_root_controller,
            matrix=matrix)
        self.connect_single(children_anims_anchor,
                            LimbAttribute.CHILDREN_ANIMS_ANCHOR)
        pm.parentConstraint(tip_joint, self.children_anims_anchor)
        pm.connectAttr(tip_joint.s, self.children_anims_anchor.s)
    # endregion
