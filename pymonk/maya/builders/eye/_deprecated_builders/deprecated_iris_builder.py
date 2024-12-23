import pymel.core as pm

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape

from smks_core.pymonk.maya.builders.eye._deprecated_builders.\
    _eye_parts_builder import _EyePartsBuilder
from smks_core.python.math_enums import Operation
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class DeprecatedIrisBuilder(_EyePartsBuilder):
    _name = 'iris'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Local properties
    # single item properties
    # eyeball_revolve_crv_node = item_limb_property(
    #     Ae.EYEBALL_REVOLVE_CRV_NODE, None)
    # iris_inner_loft_build_crv = item_limb_property(
    #     Ae.IRIS_INNER_LOFT_BUILD_CRV, None)
    # iris_outer_loft_build_crv = item_limb_property(
    #     Ae.IRIS_OUTER_LOFT_BUILD_CRV, None)
    # iris_system_outer_loft_build_crv = item_limb_property(
    #     Ae.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV, None)

    # msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    # system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    # uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def create_control_attributes(self):
        """
        Create PymelLimb attributes to control the iris settings
        """
        raise DeprecationWarning(
            'Please use EyeIrisLimbInit.create_control_attributes() '
            'method from now on.')
        # # create control attribute
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # settings = (
        #     ('radius', self.default_iris_radius, (0, 10)),
        #     ('fade', self.default_iris_fade, (0, 10)),
        #     ('radius_offset', self.default_iris_radius_offset, (0, 10)),
        #     ('inner_depth', self.default_iris_inner_depth, (-10, 10)),
        #     ('outer_depth', self.default_iris_outer_depth, (-10, 10)),
        #     ('width', self.default_iris_width, (0, 10)),
        #     ('height', self.default_iris_height, (0, 10)),
        # )
        # for label, default_value, (min_value, max_value) in settings:
        #     model_attr = DoubleAttr(f'{self._name}_{label}',
        #                             min_value=min_value, max_value=max_value,
        #                             dv=default_value)
        #     self.add_attribute(model_attr)





    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def _finish_creation(self):
        """
        DEPRECATED
        Returns:

        """
        self._create_iris_inner_loft_build_curve()
        self._create_system_lofted_surface()
        self._create_iris_outer_loft_build_curve()
        self._create_lofted_surface()
        self._create_system_msh()
        self._unfold_uvs()
        self._finish_connect_control_attributes()
        self._create_iris_fade_curve()
        self._connect_iris_fade_attribute()

        self.global_builder.finish_eyeball_creation()

        self._create_render_msh()
        self._assign_shader()

    def delete_mod(self):
        pm.delete(self.msh)
