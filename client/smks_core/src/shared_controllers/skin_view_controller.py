# Standard Libraries
from typing import List, Optional

# Pymel
import pymel.core as pm
from pymel.core import PyNode, MeshVertex
from pymel.core.nodetypes import Transform, SkinCluster

# Core
from smks_core.src.exceptions import (SelectionError, TooManyDeformablesError)
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.data_formats.skin_data_type import SkinClusterTuple
from smks_core.src.maya.decorators import undoable
from smks_core.src.pymel.ui.maya_scene_facade import MayaSceneFacade
from smks_core.src.pymel.ui.rigging_facade import MayaRiggingFacade
from smks_core.src.maya.nodes.exceptions import NoSkinClusterError
from smks_core.src.maya.nodes.node_types import check_maya_geometry_transform
from smks_core.src.maya.nodes.dag.shapes.get.cmds import (
    get_deformables_from_items)


# Core - Shared
from smks_core.src.shared_controllers.utils import (
    prepare_skin_cluster_for_copy_skin, restore_skin_cluster_after_copy_skin,
    set_geometry_from_deformable)

# Core - Qt
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


# Pymel
# from smks_core.src.pymel.core.nodes import (
#     check_skin_clusters_order, create_destination_skin_cluster_from_source,
#     get_shape_orig)
from smks_core.src.pymel.core.utils import (get_geometries_from_items,
                                            copy_skin,
                                            create_destination_skin_cluster_from_source)
from smks_core.src.pymel.core.nodes.dag.utils import get_related_transforms
from smks_core.src.pymel.core.nodes.dg.skin_clusters import (get_shape_orig,
                                                             check_skin_clusters_order)

# Pymonk
from pymonk.src.pymel.ui.skin_view_model import SkinViewModel

# Maya Tools - features
from maya_tools.src.lib.py_tools.features.skinning_panel.dialogs.\
    skin_cluster_selection_dialog import SkinClusterSelectionDialog
from maya_tools.src.lib.py_tools.features.skinning_panel.dialogs.\
    skinning_dialog import SkinningWidget


class SkinViewController(MayaRiggingFacade):
    def __init__(self, model: SkinViewModel, view: SkinningWidget):
        super().__init__()
        self._model: SkinViewModel = model
        self._view = view
        self._maya_scene = MayaSceneFacade()

    # region Properties
    @property
    def model(self) -> SkinViewModel:
        return self._model

    @property
    def influence_association(self):
        return self.model.influence_association

    @property
    def influence_association1(self):
        return self.model.influence_association1

    @property
    def influence_association2(self):
        return self.model.influence_association2

    @property
    def influence_association3(self):
        return self.model.influence_association3

    @property
    def surface_association(self):
        return self.model.surface_association

    @property
    def source_item(self):
        return self.model.source_item

    @property
    def selected_joints(self):
        return self._maya_scene.selected_joints

    @property
    def dest_geometry(self):
        return self.model.dest_geometry

    @property
    def destination_components(self):
        return self.model.destination_components

    @property
    def source_skin_clusters(self):
        return self.model.source_skin_clusters

    @property
    def dest_skin_clusters(self):
        return self.model.dest_skin_clusters

    @property
    def selected_source_skin_cluster(self):
        return self.model.selected_source_skin_cluster

    @property
    def selected_destination_skin_cluster(self):
        return self.model.selected_destination_skin_cluster

    @property
    def view(self) -> SkinningWidget:
        return self._view

    @property
    def destination_geos(self):
        return get_geometries_from_items(self.destination_components)

    @property
    def destination_geo(self):
        destination_geos = self.destination_geos
        if len(destination_geos) > 1:
            raise SelectionError('Found more than one geometry from '
                                 f'self.destination_items: '
                                 f'{self.destination_components}.')
        elif not destination_geos:
            raise SelectionError('No geometry could be found from '
                                 f'self.destination_items: '
                                 f'{self.destination_components}.')
        geo, components = self.destination_geos.items()
        return geo
    # endregion

    # region Static Methods
    @staticmethod
    def _get_skin_cluster_from_user(
            geometry: Transform, skin_clusters: list) -> SkinCluster:
        """
        Ask the user to select a single skin cluster among a list of
        skinCluster nodes.
        Args:
            skin_clusters: list of skinCluster nodes.

        Returns:
            single skinCluster node.

        """
        selection_dialog = SkinClusterSelectionDialog(geometry, skin_clusters)
        result = selection_dialog.exec_()
        if result:
            selected_skin_cluster = selection_dialog.selected_skin_cluster
            return selected_skin_cluster
    # endregion

    # region Public Methods
    def set_source_geometry_from_selection(self):
        deformable = self._maya_scene.selected_deformable
        self._set_source_geometry(deformable,
                                  self.view.source_skin_cluster_widget)
        self.set_source_item(deformable)

    def set_destination_geometry_from_selection(self):
        # use selected items to get components as well
        deformable_components = self._maya_scene.selected_deformable_components
        geometries = get_related_transforms(deformable_components)
        for item in geometries:
            check_maya_geometry_transform(f'{item}')
        self._set_destination_geometry(geometries,
                                       self.view.dest_skin_cluster_widget,
                                       selected_items=deformable_components)
        self._set_destination_components(deformable_components)

    def set_source_item(self, source_item):
        self.model.set_source_item(source_item)

    def set_selected_source_skin_cluster(self, selected_source_skin_cluster):
        self.model.selected_source_skin_cluster = selected_source_skin_cluster

    def set_destination_components(self, destination_components):
        self.model.destination_components = destination_components

    def set_selected_destination_skin_cluster(
            self, selected_destination_skin_cluster):
        self.model.selected_destination_skin_cluster = (
            selected_destination_skin_cluster)

    def set_source_skin_clusters(self, source_skin_clusters):
        self.model.source_skin_clusters = source_skin_clusters

    def set_dest_skin_clusters(self, dest_skin_clusters):
        self.model.set_dest_skin_clusters(dest_skin_clusters)

    @undoable
    @show_error_dialog
    def _copy_skin(self):
        self.model.copy_skin()

    @undoable
    @show_error_dialog
    def copy_skin_vertices(self):
        """Load source items and destination items to copy skin."""
        source_item = self.source_item
        source_skin_clusters = self.source_skin_clusters
        source_skin_cluster = pm.PyNode(self.selected_source_skin_cluster)
        dest_items = self.destination_components
        dest_skin_clusters = self.dest_skin_clusters

        dest_skin_cluster = self.selected_destination_skin_cluster
        if dest_skin_cluster:
            dest_skin_cluster = pm.PyNode(dest_skin_cluster)

        assert source_skin_cluster, (f'Expected source_skin_cluster, got: '
                                     f'{source_skin_cluster}')
        assert source_item, f'Expected self.source_item, got: {source_item}'
        assert dest_items, f'Expected dest_items, got: {dest_items}'

        assert isinstance(source_skin_cluster, SkinCluster)

        check_type(source_item, Transform)
        check_type(dest_items, list)

        shape_orig = get_shape_orig(source_skin_clusters[0], recursive=True)
        source = SkinClusterTuple(geometry=source_item,
                                  skin_clusters=source_skin_clusters,
                                  skin_cluster=source_skin_cluster)

        source.index = prepare_skin_cluster_for_copy_skin(source)
        source.shape_orig = shape_orig

        for geo, components in self.destination_geos.items():
            geometry = pm.PyNode(geo)
            dest = SkinClusterTuple(geometry=geometry,
                                    skin_clusters=dest_skin_clusters,
                                    skin_cluster=dest_skin_cluster)
            dest.index = prepare_skin_cluster_for_copy_skin(dest)

            dest_shape_orig = get_shape_orig(dest_skin_clusters[0],
                                             recursive=True)
            dest.shape_orig = dest_shape_orig

            try:
                # copy_skin(source_skin_cluster, dest_skin_cluster, source_item,
                #           component_selection=components)
                self.model.skin_action(source_skin_cluster,
                                                 dest_skin_cluster,
                                                 source_item, geo,
                                                 components=components)
            except NoSkinClusterError as e:
                LOGGER.warning(str(e))
                confirm_dialog = RoundedConfirmDialog(
                        f'{e}\nWould you like to create one automatically?')
                if confirm_dialog.exec_():
                    skin_cluster = create_destination_skin_cluster_from_source(
                            source_skin_cluster, geo)
                    self.model.set_selected_destination_skin_cluster(
                            skin_cluster)
                    copy_skin(source_item,
                              destination_geo=geo,
                              component_selection=components, mirror=None,
                              surface_association=self.surface_association,
                              influence_association=self.influence_association)
            finally:
                if dest.has_many_skin_clusters:
                    restore_skin_cluster_after_copy_skin(dest)
                    # check_skin_clusters_order(geometry, dest_skin_clusters)

        if source.has_many_skin_clusters:
            restore_skin_cluster_after_copy_skin(source)
            check_skin_clusters_order(source_item, source_skin_clusters)
    # endregion

    # region Private Methods
    def _set_selected_source_skin_cluster(self, skin_cluster: str | None):
        self.model.set_selected_source_skin_cluster(skin_cluster)
        self.view.source_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)

    def _set_selected_destination_skin_cluster(self, skin_cluster: str | None):
        LOGGER.info(f'Setting destination skin_cluster...')
        LOGGER.info(f'skin_cluster: {skin_cluster}')
        self.model.set_selected_destination_skin_cluster(skin_cluster)
        self.view.dest_skin_cluster_widget.update_selected_skin_cluster(
                skin_cluster)
        LOGGER.info(f'self.selected_destination_skin_cluster: '
                    f'{self.selected_destination_skin_cluster}')

    def _set_source_geometry(self, deformable: Transform,
                             widget: SkinClusterInputWidget):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for source_geometry and
        source_skin_clusters, as well as selected_source_skin_cluster,
        if only one source_skin_cluster is found from geometry.
        Args:
            deformable: geometry that can be deformed by a skinCluster.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        skin_clusters = set_geometry_from_deformable(
                deformable, widget, self._set_selected_source_skin_cluster)
        self.model.set_source_skin_clusters(skin_clusters)
        if not self.source_skin_clusters:
            self._set_selected_source_skin_cluster(None)  # reset field
        if len(self.source_skin_clusters) == 1:
            self._set_selected_source_skin_cluster(
                    self.source_skin_clusters[0].nodeName())

    def _set_destination_geometry(self, transforms: List[Transform],
                                  widget: SkinClusterInputWidget,
                                  selected_items: List[PyNode]=None):
        """
        Use the factorized method set_geometry_from_selection to update the
        view widgets responsible for destination_geometry and
        destination_skin_clusters, as well as
        selected_destination_skin_cluster, if only one destination_skin_cluster
        is found from geometry.
        Args:
            transforms: list of transforms which shape can be deformers by a
            skinCluster.
            selected_items: list of geometries, or specific components.
            widget: QWidget subclass instance of type SkinClusterInputWidget.
        """
        check_type(transforms, list, 'transforms')

        str_items = [str(item) for item in transforms]
        deformables = get_deformables_from_items(str_items)
        if len(deformables) > 1:
            raise TooManyDeformablesError('Expected only one deformable shape,'
                                          f' got: {deformables}.')
        self.model.set_dest_geometry(pm.PyNode(deformables[0]))
        skin_clusters = set_geometry_from_deformable(
                self.dest_geometry, widget,
                self._set_selected_destination_skin_cluster,
                selected_components=selected_items)
        self.set_dest_skin_clusters(skin_clusters)
        if not self.dest_skin_clusters:
            self._set_selected_destination_skin_cluster(None) # reset field
        if len(self.dest_skin_clusters) == 1:
            self._set_selected_destination_skin_cluster(
                    self.dest_skin_clusters[0].nodeName())

    def _set_destination_components(self, components: list[MeshVertex]):
        self.model.set_destination_components(components)
    # endregion
