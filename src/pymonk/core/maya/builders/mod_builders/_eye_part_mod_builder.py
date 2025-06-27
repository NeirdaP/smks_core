from typing import List

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.attribute_types import BoolAttr
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.maya.builders.mod_builders.eye_mod_builder import (
    EyeModBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.python.maths.scalars.operations.enums import Operation
from smks_core.src.python.maths.scalars.operations.utils import (
    get_has_min_value, get_dv)
from smks_core.src.python.maths.constants import AXES
from smks_core.src.maya.rigging.blendshape_tools import add_output_blendshape
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType


class _EyePartModBuilder(EyeModBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.width_axis_name = [axis for axis in AXES if axis not in (
            self.aim_axis_name, self.up_axis_name)][0]

    @property
    def default_eyeball_sections(self):
        return self.limb.default_settings.default_eyeball_sections

    @property
    def name(self) -> str:
        return self.unique_label

    @property
    def lofted_surf_grp(self) -> Transform:
        return self.limb.lofted_surf_grp

    @property
    def revolved_surf_grp(self):
        return self.limb.revolved_surf_grp

    @property
    def loft_build_crv_grp(self):
        return self.limb.loft_build_crv_grp

    @property
    def revolve_build_crv_grp(self):
        return self.limb.revolve_build_crv_grp

    @property
    def eyeball_revolve_crv(self):
        return self.limb.eyeball_revolve_crv

    @property
    def eyeball_revolve_crv_node(self):
        return self.limb.eyeball_revolve_crv_node

    @property
    def eyeball_revolve_surf(self):
        return self.limb.eyeball_revolve_surf

    @property
    def pupil_revolve_surf(self) -> Attribute:
        return self.limb.pupil_revolve_surf

    @property
    def lofted_surf_attr_name(self) -> CustomAttribute:
        return BoolAttr(f'{self.name}_lofted_surf')

    @property
    def loft_build_crvs_attr_name(self) -> CustomAttribute:
        return BoolAttr(f'{self.name}_loft_build_crvs')

    @property
    def lofted_surf(self) -> Transform:
        return self.limb.get_single(self.lofted_surf_attr_name)

    @lofted_surf.setter
    def lofted_surf(self, element):
        self.limb.connect_single(element, self.lofted_surf_attr_name)

    @property
    def loft_build_crvs(self) -> List[Transform]:
        return self.limb.get_single(self.loft_build_crvs_attr_name)

    @loft_build_crvs.setter
    def loft_build_crvs(self, element):
        self.limb.connect_single(element, self.loft_build_crvs_attr_name)



    def _add_clone_attrs(self, limb_attribute: LimbAttribute,
                         operation: Operation=Operation.ADD,
                         factor=None) -> Attribute:
        """
        Duplicate given pymel_limb_attr both onto self.anim_offset_grp and
        self.limb_system_grp.
        original pymel_limb_attr and anim_offset_attr's values are then
        connected to an addDoubleLinear node to sum up their values and then
        connected into the system_grp_attr
        Args:
            limb_attribute: Limb attribute to clone and connect.
            operation: add or mult depending on the desired operation.

        Returns:
            system_grp_attr
        """
        limb_model_attr = self.limb.attribute.get(limb_attribute)
        LOGGER.info(f'{get_(1)}pymel_limb_attr: {limb_model_attr}')
        ln = limb_model_attr.attrName()

        dv = get_dv(operation, factor=factor)
        # dv = pm.addAttr(limb_model_attr, q=True, dv=True)
        kwargs_override = {'hasMinValue': get_has_min_value(operation),
                           'hasMaxValue': False,
                           'dv': dv}

        anim_offset_attr = duplicate_attribute(limb_model_attr,
                                               self.anim_offset_grp,
                                               prefix='',
                                               kwargs_override=kwargs_override)
        anim_offset_attr.set(dv)
        system_grp_attr = duplicate_attribute(limb_model_attr,
                                              self.limb_system_grp,
                                              prefix='')
        LOGGER.info(f'{get_(1)}anim_offset_attr: {anim_offset_attr}')
        LOGGER.info(f'{get_(1)}system_grp_attr: {system_grp_attr}')

        output_attr = self._operate_two_attributes(limb_model_attr,
                                                   anim_offset_attr, ln,
                                                   operation=operation)
        pm.connectAttr(output_attr, system_grp_attr)
        return system_grp_attr

    def _create_render_msh(self):
        self.msh, bs_node = add_output_blendshape(self.system_msh)
        pm.rename(self.msh, self.get_name(MayaShapeType.MESH))
        pm.parent(self.msh, self.limb_msh_grp, r=True)

    def _create_lofted_surface(self):
        LOGGER.info(f'Creating lofted surface from self.loft_build_crvs: '
                    f'{self.loft_build_crvs}')
        loft_nodes = pm.loft(self.loft_build_crvs, d=1, ch=True,
                             n=self.get_name(MayaShapeType.NURBS_SURFACE,
                                             extra_part='lofted'))
        self.lofted_surf = loft_nodes[0]
        eyeball_surf_node = loft_nodes[1]

        lofted_surf_grp = self.lofted_surf_grp
        if not lofted_surf_grp:
            raise PymonkException(f'lofted_surf_grp {lofted_surf_grp} not '
                                  f'found.')
        pm.parent(self.lofted_surf, lofted_surf_grp)

    def delete_mod(self):
        pm.delete(self.msh)
