from smks_core.logging import LOGGER
import pymel.core as pm

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.plugins import load_plugin
from smks_core.pymonk.maya.builders.eye._deprecated_builders.\
    _deprecated_eye_parts_builder import _DeprecatedEyePartsBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.shapes.enums import MayaShape


class DeprecatedEyeballBuilderDeprecated(_DeprecatedEyePartsBuilder):
    _name = 'eyeball'

    # msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    # system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    # uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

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
        name = self.get_name(MayaNodeType.CONTROLLER, self.name)
        self.anim, self.anim_node = pm.circle(normal=self.aim_vector, n=name)
        pm.parent(self.anim, self.limb.aim_anim, relative=True)
        pm.connectAttr(self.limb_system_grp.real_eyeball_radius,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)

        eyeball_ratio_offset_attr = add_attr(self.anim,
                                             MayaAttributeType.DOUBLE,'radius')
        pm.connectAttr(eyeball_ratio_offset_attr,
                       self.limb.anim_offset_grp.eyeball_ratio)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/


    def delete_mod(self):
        pm.delete(self.msh)