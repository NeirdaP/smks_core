from smks_core.api.geometries_tool._geometries_model import GeometriesModel
from smks_core.src.maya.facades.rigging_facade import MayaRiggingFacade
from smks_core.src.maya.rigging.connections import (select_in_msh,
                                                    select_out_msh,
                                                    connect_meshes)
from smks_core.src.python.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.dialogs.geometries_dialog import GeometriesMayaWidget


class GeometriesController:
    def __init__(self, model: GeometriesModel, view: GeometriesMayaWidget):
        self._model = model
        self._view = view

        self._rigging_facade = MayaRiggingFacade()

        self._signals_to_slots = {
            view.select_in_mesh_clicked: self.select_in_mesh,
            view.select_out_mesh_clicked: self.select_out_mesh,
            view.connect_meshes_clicked: self.connect_out_to_in_mesh,
        }
        connect_signals_to_slots(self._signals_to_slots)

    @property
    def selected_transforms(self):
        return self._rigging_facade.selected_transforms

    def run(self):
        self._view.show()

    def select_in_mesh(self):
        select_in_msh(self.selected_transforms)

    def select_out_mesh(self):
        select_out_msh(self.selected_transforms)

    def connect_out_to_in_mesh(self):
        """
        Connect first selected mesh shape's outMesh attribute into the last
        selected mesh shape's inMesh attribute.
        :return:
        """
        source_msh, dest_msh = self.selected_transforms
        connect_meshes(source_msh, dest_msh)
