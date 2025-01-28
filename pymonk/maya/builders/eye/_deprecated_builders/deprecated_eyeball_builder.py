from smks_core.pymonk.maya.builders.eye._deprecated_builders.\
    _deprecated_eye_parts_builder import _DeprecatedEyePartsBuilder


class DeprecatedEyeballBuilderDeprecated(_DeprecatedEyePartsBuilder):
    # _name = 'eyeball'

    # msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    # system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    # uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def create_control_attributes(self):
        """
        Create Eyeball control attributes on PymelLimb
        """
        raise DeprecationWarning(
            'Please use EyeEyeballLimbInit.create_control_attributes() '
            'method from now on.')
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # default_eyeball_ratio_model_attr = DoubleAttr(
        #     f'{self._name}_ratio', min_value=0.01, max_value=1.0,
        #     dv=self.default_eyeball_ratio)
        # self.add_attribute(default_eyeball_ratio_model_attr)

    def _create_part_anim(self):
        raise DeprecationWarning('Please use '
                                 'EyeballRigBuilder._create_part_anim() '
                                 'method instead.')

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def delete_mod(self):
        # pm.delete(self.msh)
        raise DeprecationWarning('Please use '
                                 'EyePartMixin.delete() '
                                 'method instead.')
