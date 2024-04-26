import pymel.core as pm

from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import (BoolAttr, )
from smks_core.maya import convert_geometries
from smks_core.maya.attributes.add import add_attr

from smks_core.maya.shapes import MayaShapes
from smks_core.pymonk.builders.eye.sub_builders._eye_parts_builder import (
    _EyePartsBuilder)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import item_limb_property


class PupilBuilder(_EyePartsBuilder):
    _name = 'pupil'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Local properties
    msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/




    def create_control_attributes(self):
        """
        Create pupil control attribute
        """
        raise DeprecationWarning(
            'Please use EyePupilLimbInit.create_control_attributes() '
            'method from now on.')
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # shared_kwargs = {'min_value': 0.0, 'max_value': 10.0}
        # settings = (
        #     ('radius', self.default_pupil_radius),
        #     ('depth', self.default_pupil_depth),
        #     ('width', self.default_pupil_width),
        #     ('height', self.default_pupil_height),
        # )
        # for label, default_value in settings:
        #     # self.pymel_limb.add_attr('double', f'{self._name}_{label}',
        #     #                          dv=default_value, **shared_kwargs)
        #     model_attr = DoubleAttr(f'{self._name}_{label}', dv=default_value,
        #                             **shared_kwargs)
        #     self.add_attribute(model_attr)





    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector,
            n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.system_grp.real_pupil_radius, self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)
        self.anim.sy.set(lock=True)

        settings = (('width', self.anim.scaleX,
                     self.anim_offset_grp.pupil_width),
                    ('height', self.anim.scaleZ,
                     self.anim_offset_grp.pupil_height))
        for label, anim_attr, offset_grp_attr in settings:
            # ratio_mdl = self._create_node('multDoubleLinear',
            #                               f'pupil_{label}_ratio')
            # pm.connectAttr(anim_attr, ratio_mdl.input1)
            # ratio_mdl.input2.set(10)
            # pm.connectAttr(ratio_mdl.output, offset_grp_attr)
            pm.connectAttr(anim_attr, offset_grp_attr)

        pm.transformLimits(self.anim, enableScaleX=(True, True), sx=(0, 1),
                           enableScaleZ=(True, True), sz=(0, 1))

        pupil_radius_attr = add_attr(self.anim, 'double', 'radius')
        pupil_depth_attr = add_attr(self.anim, 'double', 'depth')
        pm.connectAttr(pupil_radius_attr, self.anim_offset_grp.pupil_radius)
        pm.connectAttr(pupil_depth_attr, self.anim_offset_grp.pupil_depth)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        """Create curve"""
        raise DeprecationWarning('Please run EyePupilModBuilder.build() from '
                                 'now on.')
        # self._create_build_curves()
        # self._create_revolve_surface()
        # self._create_system_attributes()
        # self._connect_pupil_attributes()
        # self._create_system_msh()
        # self._unfold_uvs()
        # self._create_render_msh()
        # self._assign_shader()
        # self.global_builder.finish_iris_creation()

    def delete_mod(self):
        pm.delete(self.msh)
