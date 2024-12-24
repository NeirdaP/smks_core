from smks_core.pymonk.maya.builders.eye._deprecated_builders._deprecated_eye_parts_builder import (
    _DeprecatedEyePartsBuilder)


class DeprecatedCorneaBuilderDeprecated(_DeprecatedEyePartsBuilder):
    _name = 'cornea'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _assign_shader(self):
        super()._assign_shader()
        self.shader.transparency.set(self.cornea_transparency)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_control_attributes(self):
        raise DeprecationWarning(
            'Please use EyeCorneaLimbInit.create_control_attributes() '
            'method from now on.')
        pass

    def delete_mod(self):
        raise DeprecationWarning(
            'Please use _AbstractEyeModBuilder.delete_mod() method from now '
            'on.')
        # pm.delete(self.msh)
