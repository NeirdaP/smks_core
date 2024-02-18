import pymel.core as pm

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.utils.maya.axes import AXES
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import \
    DoubleAttr


class FkStretchRigBuilder(FkRigBuilder):
    """
    Fk Stretch Rig builder that creates a tip controller at the tip of the
    last children in the chain
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.update({Ae.STRETCH_AMOUNT,
                                        Ae.MASS_COMP_AMOUNT})

    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return self.stretch_amount_attr

    def _get_default_length_attr(self):
        return self._get_length_attr(self.extended_skin_joints[0],
                                     self.extended_skin_joints[-1])

    def _get_current_length_attr(self):
        return self._get_length_attr(self.extended_skin_joints[0],
                                     self.extended_skin_joints[-1])

    def _create_stretch_anim(self, joint):
        kwargs = {'matrix': pm.xform(joint, q=True, ws=True, matrix=True)}
        radius = joint.radius.get() * .2
        parent = self.fk_anims[-1]
        stretch_null = self._create_null('stretch', parent=parent, **kwargs)
        stretch_anim = self._create_anim('stretch',
                                         shape_direction=self.aim_vector,
                                         shape_preset='Arrow',
                                         scale=(radius, ) * 3,
                                         parent=stretch_null, **kwargs)
        self._set_anim_color(stretch_anim, self.switch_color)
        pm.parentConstraint(stretch_anim, joint)
        return stretch_anim

    def _connect_stretch_and_squash_attrs(self, optional_stretch_ratio_attr,
                                          optional_mass_comp_attr, item):
        for axis in AXES:
            # source = self._get_mass_comp_source_attr(
            #     axis, optional_stretch_ratio_attr, optional_mass_comp_attr)
            source = optional_mass_comp_attr
            if axis == self.abs_aim_vector_name:
                source = optional_stretch_ratio_attr
            destination = f'{item}.s{axis}'
            # destination = self._get_mass_comp_destination_attr(item, axis)
            pm.connectAttr(source, destination, force=True)

    def _add_double_sys_attr(self, *args, **kwargs):
        model_attr = DoubleAttr(*args, **kwargs)
        return self._add_model_attribute(self.system_grp, model_attr)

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
        pm.parent(self.tip_joint, self.global_skin_grp)

    def build(self):
        self._pre_build()
        self._create_tip_joint()
        self.system_grp = self._create_group('system')

        self._initialize_attribute(Ae.STRETCH_AMOUNT)
        self._initialize_attribute(Ae.MASS_COMP_AMOUNT)

        stretch_anim = self._create_stretch_anim(self.tip_joint)

        current_length_attr = self._get_current_length_attr()
        dv = current_length_attr.get()  # default length value
        system_default_length_attr = self._get_system_default_length_attr(dv)
        pm.connectAttr(current_length_attr, system_default_length_attr)

        system_current_length_attr = self._get_system_current_length_attr(dv)

        system_stretch_ratio_attr = self._get_system_stretch_ratio_attr(
            system_default_length_attr, system_current_length_attr)

        system_volume_preservation_attr = (
            self._get_system_volume_preservation_attr(system_stretch_ratio_attr))

        global_scaled_length_attr = self._get_mult_double_attr(
            system_default_length_attr, self.global_scale_attr)

        optional_stretch_ratio_attr = self._get_optional_stretch_ratio_attr(
            system_stretch_ratio_attr, blender=self.default_stretch_blender)
        optional_volume_preservation_attr = self._get_optional_mass_comp_attr(
            system_volume_preservation_attr)

        for i, joint in enumerate(self.skin_joints):
            self._connect_stretch_and_squash_attrs(
                optional_stretch_ratio_attr, optional_volume_preservation_attr,
                joint)

        self._post_build()
