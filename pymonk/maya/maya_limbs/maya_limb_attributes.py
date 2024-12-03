import pymel.core as pm
from pymel.core import Attribute

from smks_core.logging import LOGGER
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limbs.maya_limb_methods import MayaLimbMethods


class MayaLimbAttributes(MayaLimbMethods):
    @property
    def side_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.SIDE)

    @property
    def radius_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.RADIUS)

    @property
    def add_fk_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.ADD_FK)

    @property
    def add_ik_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.ADD_IK)

    @property
    def fk_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.FK)

    @property
    def ik_attr(self) -> Attribute:
        return self.attribute.get(AttributeRegistry.IK)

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
    def pin_amount_attr(self):
        return self.attribute.get(AttributeRegistry.PIN_AMOUNT)

    @property
    def length1_offset_attr(self):
        return self.attribute.get(AttributeRegistry.LENGTH1_OFFSET)

    @property
    def length2_offset_attr(self):
        return self.attribute.get(AttributeRegistry.LENGTH2_OFFSET)