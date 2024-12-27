import pymel.core as pm

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType

from smks_core.pymonk.maya.builders.eye._deprecated_builders.\
    _deprecated_eye_parts_builder import _DeprecatedEyePartsBuilder


class DeprecatedSpecularBuilderDeprecated(_DeprecatedEyePartsBuilder):
    _name = 'specular'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    # system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    # uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    @property
    def specular_voffset_attr(self):
        return self.limb.attribute.get(f'{self._name}_vertical_offset')

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/


    def create_control_attributes(self):
        raise DeprecationWarning(
            'Please use EyeSpecularLimbInit.create_control_attributes() '
            'method from now on.')
        # # create control attribute
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # settings = (
        #     ('radius', self.default_specular_radius, (0.001, 10)),
        #     ('depth_ratio', self.default_specular_depth_ratio, (-10, 10)),
        #     ('vertical_offset', self.default_specular_voffset, (-10, 10)),
        #     ('horizontal_offset', self.default_specular_hoffset, (-10, 10)),
        # )
        # attributes = []
        # for label, default_value, (min_value, max_value) in settings:
        #     model_attr = DoubleAttr(f'{self._name}_{label}', dv=default_value,
        #                             min_value=min_value, max_value=max_value)
        #     attributes.append(self.add_attribute(model_attr))



    def _create_part_anim(self):
        raise DeprecationWarning('Moved to SpecularRigBuilder.build()')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # def delete_mod(self):
    #     pm.delete(self.msh)
