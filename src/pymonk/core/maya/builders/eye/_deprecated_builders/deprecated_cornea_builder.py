from smks_core.src.pymonk.core.maya.builders.eye import (
    _DeprecatedEyePartsBuilder)


class DeprecatedCorneaBuilderDeprecated(_DeprecatedEyePartsBuilder):
    # _name = 'cornea'

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/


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
