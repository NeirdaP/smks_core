from typing import Set

import pymel.core as pm
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_limb_methods import MayaLimbMethods


class MayaLimbAttributes(MayaLimbMethods):

    def __init__(self, model):
        super().__init__(model)
        self._setting_attributes = {LimbAttribute.LIMB_GEOMETRIES,
                                    LimbAttribute.FK_ANIMS,
                                    LimbAttribute.IK_ANIMS,
                                    LimbAttribute.MICRO_ANIMS,
                                    LimbAttribute.LEADER_ANIMS}
        self.deletable_attributes = {LimbAttribute.FOLLOWERS, }

    @property
    def valid_attributes(self) -> Set[Attribute]:
        valid_attributes = set(self.deletable_attributes)
        valid_attributes.update(self._setting_attributes)
        return valid_attributes

    @property
    def side_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.SIDE)

    @property
    def radius_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.RADIUS)

    @property
    def aim_vector_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.AIM_VECTOR)

    @property
    def add_fk_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.ADD_FK)

    @property
    def add_ik_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.ADD_IK)

    @property
    def fk_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.FK)

    @property
    def ik_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.IK)

    @property
    def ik_anim_attr(self) -> Attribute:
        input_connections = pm.listConnections(self.ik_attr, p=True, s=True,
                                               d=False)
        if not input_connections:
            return self.ik_attr

        assert len(input_connections) == 1, ('Expected only one connection, '
                                             'got {input_connections}.')
        leader_attr = pm.PyNode(input_connections[0])
        LOGGER.warning(f'self.ik_attr ({self.ik_attr}) has incoming '
                       f'connections. Returning leader_attr ({leader_attr}) '
                       f'instead.')
        return leader_attr

    @property
    def stretch_amount_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.STRETCH_AMOUNT)

    @property
    def mass_comp_amount_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.MASS_COMP_AMOUNT)

    @property
    def pin_amount_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.PIN_AMOUNT)

    @property
    def length1_offset_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.LENGTH1_OFFSET)

    @property
    def length2_offset_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.LENGTH2_OFFSET)
