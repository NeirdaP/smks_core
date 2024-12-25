import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.exceptions import AttributeNameError
from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.mod_builders._base_eye_mod_builder\
    import _BaseEyeModBuilder
from smks_core.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeEyeballModBuilder(_BaseEyeModBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self.allowed_elements.update({EyeLimbAttribute.EYEBALL_REVOLVE_CRV,
                                      EyeLimbAttribute.EYEBALL_REVOLVE_CRV_NODE,
                                      EyeLimbAttribute.EYEBALL_LOFT_BUILD_CRVS})

    @property
    def eye_part(self):
        return 'eyeball'

    @property
    def msh(self):
        return self.limb.get_single(EyeLimbAttribute.EYEBALL_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, EyeLimbAttribute.EYEBALL_MSH)

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.EYEBALL_SYSTEM_MSH

    @property
    def surf(self):
        return self.lofted_surf

    def _create_build_curves(self):
        # create circle arc curve
        name = self.get_name(MayaShape.NURBS_CURVE, extra_part='_revolve')
        circle_nodes = pm.circle(sw=180, normal=self.up_vector, n=name)
        eyeball_revolve_crv = circle_nodes[0]
        self.connect_single(eyeball_revolve_crv,
                            EyeLimbAttribute.EYEBALL_REVOLVE_CRV)
        eyeball_revolve_crv_node = circle_nodes[1]
        self.connect_single(eyeball_revolve_crv_node,
                            EyeLimbAttribute.EYEBALL_REVOLVE_CRV_NODE)

        # Apply 90 degrees rotation on Y to get the correct portion of the arc
        # for the eyeball revolve
        # self.eyeball_revolve_crv.rotate.set(90, 90, 0)

        pm.parent(self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        LOGGER.debug('self.eyeball_revolve_crv: {self.eyeball_revolve_crv}')

    def _create_nurbs_geometry(self):
        # generate nurbs geometry
        aim_vector = self.aim_vector
        revolve_nodes = pm.revolve(self.eyeball_revolve_crv,
                                   axis=aim_vector,
                                   sections=self.default_eyeball_sections,
                                   n=self.get_name(MayaShape.NURBS_SURFACE))
        eyeball_revolve_surf = revolve_nodes[0]
        self.connect_single(eyeball_revolve_surf,
                            EyeLimbAttribute.EYEBALL_REVOLVE_SURF)

        eyeball_revolve_surf_node = revolve_nodes[1]

        pm.parent(self.eyeball_revolve_surf, self.revolved_surf_grp)

    def _create_loft_build_curves(self):
        """
        TODO - Explain why 21?
        Returns:

        """
        _eyeball_loft_build_crvs = []
        for u in range(21):
            name = self.get_name(MayaShape.NURBS_CURVE,
                                 extra_part=f'eyeball_loft{u + 1}')
            crv, node = pm.duplicateCurve(
                    self.eyeball_revolve_surf.u[float(u) / 20],
                    ch=True, rn=0, local=0, n=name)
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.loft_build_crv_grp)
            pm.setAttr(f'{node}.relativeValue', True)
            self.connect_multi(crv, EyeLimbAttribute.EYEBALL_LOFT_BUILD_CRVS)

    def _create_system_attributes(self):
        """
        Add the 3 following attributes to self.limb_system_grp:
            - eyeball_radius
            - eyeball_aperture
            - eyeball_tip on system_grp
        """
        for base_name in (f'real_{self.eye_part}_radius',
                          f'{self.eye_part}_aperture',
                          f'{self.eye_part}_tip'):
            add_attr(self.limb_system_grp, MayaAttributeType.DOUBLE, base_name)

    def _connect_system_attributes(self):
        try:
            system_grp_eye_radius_attr = self._add_clone_attrs(
                EyeLimbAttribute.EYE_RADIUS)
        except AttributeNameError as e:
            LOGGER.warning(str(e))
        system_grp_eyeball_ratio_attr = self._add_clone_attrs(
            EyeLimbAttribute.EYEBALL_RATIO)

        # Eyeball Radius Attribute
        real_eyeball_radius_mdl = self._create_node(
                MayaNodeType.MULT_DOUBLE_LINEAR, extra_part='real_eyeball_radius')

        self.limb_system_grp.eye_radius.connect(real_eyeball_radius_mdl.input1)
        self.limb_system_grp.eyeball_ratio.connect(
                real_eyeball_radius_mdl.input2)
        (real_eyeball_radius_mdl.output.connect(
                self.limb_system_grp.real_eyeball_radius))

        # Output
        self.limb_system_grp.real_eyeball_radius.connect(
                self.eyeball_revolve_crv_node.radius)

        self.eyeball_revolve_crv_info = self._create_node(
                MayaNodeType.CURVE_INFO, 'eyeball_revolve_crv')
        self.eyeball_revolve_crv.getShape().worldSpace[0].connect(
                self.eyeball_revolve_crv_info.inputCurve)
        LOGGER.debug(f'self.aim_vector_name: {self.aim_vector_name}')
        LOGGER.debug(f'self.abs_aim_vector_name: {self.abs_aim_vector_name}')
        aim_attr = pm.PyNode(f'{self.eyeball_revolve_crv_info}.'
                             f'controlPoints[10].'
                             f'{self.abs_aim_vector_name}Value')
        aim_attr.connect(self.limb_system_grp.eyeball_tip)

        width_attr = pm.PyNode(f'{self.eyeball_revolve_crv_info}.'
                               f'controlPoints[10].'
                               f'{self.width_axis_name}Value')
        width_attr.connect(self.limb_system_grp.eyeball_aperture)

    def build(self):
        self._create_build_curves()
        self._create_nurbs_geometry()
        self._create_loft_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()
