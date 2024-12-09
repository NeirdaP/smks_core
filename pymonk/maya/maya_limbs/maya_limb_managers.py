from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.maya.maya_limb_managers.\
    maya_limb_attribute_value_manager import MayaLimbAttributeValueManager
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_elements_manager\
    import MayaLimbElementsManager
from smks_core.pymonk.maya.maya_limb_managers.\
    maya_limb_graph_representation_manager import (
        MayaLimbGraphRepresentationManager)

from smks_core.pymonk.maya.maya_limb_managers.maya_limb_hierarchy_manager\
    import MayaLimbHierarchyManager

from smks_core.pymonk.maya.maya_limb_managers.maya_limb_naming_manager import (
    MayaLimbNamingManager)



class MayaLimbManagers(Limb):
    @property
    def attribute(self) -> MayaLimbAttributeValueManager:
        if self._attribute is None:
            self._attribute = MayaLimbAttributeValueManager(self)
        return self._attribute

    @property
    def hierarchy(self) -> MayaLimbHierarchyManager:
        if self._hierarchy is None:
            self._hierarchy = MayaLimbHierarchyManager(self)
        return self._hierarchy

    @property
    def elements(self) -> MayaLimbElementsManager:
        if self._elements is None:
            self._elements = MayaLimbElementsManager(self)
        return self._elements

    @property
    def graph_representation(self) -> MayaLimbGraphRepresentationManager:
        if self._graph_representation is None:
            self._graph_representation = MayaLimbGraphRepresentationManager(
                    self)
        return self._graph_representation

    @property
    def naming(self) -> MayaLimbNamingManager:
        if self._naming is None:
            self._naming = MayaLimbNamingManager(self)
        return self._naming
