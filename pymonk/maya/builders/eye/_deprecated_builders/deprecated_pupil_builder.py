import pymel.core as pm

from smks_core.pymonk.maya.builders.eye._deprecated_builders._deprecated_eye_parts_builder import _DeprecatedEyePartsBuilder
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class DeprecatedPupilBuilderDeprecated(_DeprecatedEyePartsBuilder):
    # _name = 'pupil'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Local properties
    # msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    # system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    # uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)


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
        raise DeprecationWarning('Moved to '
                                 'PupilRigBuilder._create_part_anim().')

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
