import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.mod_builders._base_eye_mod_builder\
    import _BaseEyeModBuilder
from smks_core.pymonk.maya.eye_limb_attributes import EyeLimbAttribute


class EyeIrisModBuilder(_BaseEyeModBuilder):
    @property
    def eye_part(self):
        return 'iris'

    @property
    def msh(self):
        return self.limb.get_single(EyeLimbAttribute.IRIS_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, EyeLimbAttribute.IRIS_MSH)

    @property
    def iris_radius_pymel_limb_attr(self):
        return self.limb.model.iris_radius

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.IRIS_SYSTEM_MSH

    # eyeball_revolve_surf = item_limb_property(
    #         LimbAttribute.EYEBALL_REVOLVE_SURF, None)

    @property
    def surf(self):
        return self.lofted_surf

    def _connect_control_attributes(self):
        system_iris_radius_attr = self._add_clone_attrs(
            self.iris_radius_pymel_limb_attr)

        # connect attributes
        set_range = self._create_node('setRange', 'iris_revolve')

        # Iris Radius (X channel)
        pm.connectAttr(system_iris_radius_attr, set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(180)
        set_range.maxX.set(90)
        pm.connectAttr(set_range.outValueX,
                       self.eyeball_revolve_crv_node.sweep)

    def _create_system_attributes(self):
        iris_depth_min_attr = add_attr(self.limb_system_grp,
                                       MayaAttributeType.DOUBLE,
                                       'iris_depth_min')
        iris_depth_max_attr = add_attr(self.limb_system_grp,
                                       MayaAttributeType.DOUBLE,
                                       'iris_depth_max')

    def _connect_system_attributes(self):
        # Min
        iris_depth_min_add = self._create_node(MayaNodeType.ADD_DOUBLE_LINEAR,
                                               'iris_depth_min')
        iris_depth_min_mult = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                                'iris_depth_min')

        pm.connectAttr(self.limb_system_grp.eyeball_tip,
                       iris_depth_min_add.input1)
        iris_depth_min_mult.input1.set(-.5)
        pm.connectAttr(self.limb_system_grp.real_eyeball_radius,
                       iris_depth_min_mult.input2)
        pm.connectAttr(iris_depth_min_mult.output, iris_depth_min_add.input2)
        pm.connectAttr(iris_depth_min_add.output,
                       self.limb_system_grp.iris_depth_min)

        # Max
        iris_depth_max_add = self._create_node(MayaNodeType.ADD_DOUBLE_LINEAR,
                                               'iris_depth_max')
        iris_depth_max_mult = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                                'iris_depth_max')
        self.limb_system_grp.eyeball_tip.connect(iris_depth_max_add.input1)

        iris_depth_max_mult.input1.set(.5)
        self.limb_system_grp.real_eyeball_radius.connect(
                iris_depth_max_mult.input2)
        iris_depth_max_mult.output.connect(iris_depth_max_add.input2)
        iris_depth_max_add.output.connect(self.limb_system_grp.iris_depth_max)

    def _create_iris_system_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applied on it."""
        name = self.get_name(MayaShape.NURBS_CURVE,
                              'system_outer_loft_build')
        crv, node = pm.duplicateCurve(self.eyeball_revolve_surf.u[0.0],
                                      ch=True, rn=0, local=0, n=name)
        self.connect_single(crv,
                            EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV)
        self.connect_single(
                node, EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV_NODE)
        # self.iris_system_outer_loft_build_crv = pm.PyNode(crv)

        self.iris_system_outer_loft_build_crv_node = pm.PyNode(node)

        self.iris_system_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(crv, self.loft_build_crv_grp)

    def build(self):
        # self.naming.core_name = f'{self.unique_label}_{self.eye_part}'
        self._connect_control_attributes()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_iris_system_outer_loft_build_curve()
