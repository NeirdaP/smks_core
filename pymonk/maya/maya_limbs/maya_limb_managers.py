from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.limbs.limb_progress_manager import LimbProgressManager
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_attribute_value_manager import (
    MayaLimbAttributeValueManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_connection_manager import (
    MayaLimbConnectionManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_elements_manager import (
    MayaLimbElementsManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_graph_representation_manager import (
    MayaLimbGraphRepresentationManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_guides_builder_manager import (
    MayaLimbGuidesBuilderManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_hierarchy_manager import (
    MayaLimbHierarchyManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_mod_builder_manager import (
    MayaLimbModBuilderManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_naming_manager import (
    MayaLimbNamingManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_post_rig_builder_manager import (
    MayaLimbPostRigBuilderManager)
from smks_core.pymonk.maya.maya_limb_managers.maya_limb_rig_builder_manager import (
    MayaLimbRigBuilderManager)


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
    def connections(self) -> MayaLimbConnectionManager:
        if self._connections is None:
            self._connections = MayaLimbConnectionManager(self)
        return self._connections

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

    @property
    def guide(self) -> MayaLimbGuidesBuilderManager:
        if self._guide is None:
            self._guide = MayaLimbGuidesBuilderManager(self)
        return self._guide

    @property
    def mod(self) -> MayaLimbModBuilderManager:
        if self._mod is None:
            self._mod = MayaLimbModBuilderManager(self)
        return self._mod

    @property
    def rig(self) -> MayaLimbRigBuilderManager:
        if self._rig is None:
            self._rig = MayaLimbRigBuilderManager(self)
        return self._rig

    @property
    def post_rig(self) -> MayaLimbPostRigBuilderManager:
        if self._post_rig is None:
            self._post_rig = MayaLimbPostRigBuilderManager(self)
        return self._post_rig

    @property
    def progress(self) -> LimbProgressManager:
        if self._progress is None:
            self._progress = LimbProgressManager(self)
        return self._progress
