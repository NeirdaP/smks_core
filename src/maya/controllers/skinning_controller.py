from typing import List

import pymel.core as pm
from pymel.core.nodetypes import SkinCluster, Transform

from smks_core.src.logging import LOGGER, get_
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.skinning_facade import SkinningFacade
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster_config_dict, get_skin_cluster, get_only_skinned_items)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.pymel import (
    update_dest_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import copy_skin

from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog


class SkinningController:
    """
    Concern: Handle Skinning Action that require view or model actions such as:
    - ConfirmDialog
    - Query surfaceAssociation and influenceAssociation from model
    """
    def __init__(self, model, view):
        super().__init__()
        self._model = model
        self._view = view
        self._maya_scene = MayaSceneFacade()
        self._skinning_facade = SkinningFacade()

    @property
    def selected_deformables(self):
        return self._maya_scene.selected_deformables

    @property
    def deformable_item(self):
        selected_deformables = self.selected_deformables
        return selected_deformables[0] if selected_deformables else ''

    @property
    def selected_skinned_items(self):
        return get_only_skinned_items(self.selected_deformables)

    @property
    def skinned_item(self):
        return get_only_skinned_items([self.deformable_item, ])[0]

    @property
    def yes_for_all(self):
        return self._model.yes_for_all

    @property
    def surface_association(self):
        return self._model.surface_association

    @property
    def influence_association(self):
        return self._model.influence_association

    def copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        LOGGER.info('running copy_skin...')
        selected_deformables = self.selected_deformables
        source_item = selected_deformables.pop(-1)
        LOGGER.info(f'source_item: {source_item}')

        destination_geos = selected_deformables
        LOGGER.info('running copy_skin...')
        LOGGER.info(f'source_item: {source_item}')
        source_skin_cluster = self._skinning_facade.get_source_skin_cluster(
                source_item)

        LOGGER.info(f'destination_geos: {destination_geos}')
        for destination_geo in destination_geos:
            dest_skin_cluster = get_skin_cluster(destination_geo)
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            self._skin_action(source_skin_cluster=source_skin_cluster,
                              dest_skin_cluster=dest_skin_cluster,
                              source_geo=source_item,
                              destination_geo=destination_geo, mirror=None)

    def copy_skin_from_proxy(self, source_skin_proxy,
                             mirror: MirrorTuple = None):
        assert isinstance(source_skin_proxy, pm.nt.Transform), (
            f'Expected a transform node, got: {source_skin_proxy}')
        destination_geometries = self._maya_scene.selected_deformables
        self._skinning_facade.copy_skin_from_proxy(source_skin_proxy,
                                                   destination_geometries)

    # region Private Methods
    @undoable
    def _skin_action(self, source_skin_cluster: SkinCluster,
                     dest_skin_cluster: SkinCluster, source_geo: Transform,
                     destination_geo: Transform, components: List = None,
                     mirror: MirrorTuple = None):
        """
        Prepare given geometries before performing copy skin
        Args:
            source_skin_cluster:
            dest_skin_cluster:
            source_geo:
            destination_geo:
            components:
            mirror:

        Returns:

        """
        config_dict = get_skin_cluster_config_dict(source_skin_cluster, mirror)
        if not dest_skin_cluster:
            joints = config_dict.pop(SkinClusterArg.INFLUENCE)
            dest_skin_cluster = create_skin_cluster(destination_geo, joints,
                                                    **config_dict)
            config_dict[SkinClusterArg.INFLUENCE] = joints
        LOGGER.info(f'{get_(1)}dest_skin_cluster: {dest_skin_cluster}')

        if self._confirm_skin_cluster_weights_copy(source_skin_cluster,
                                                   dest_skin_cluster):
            update_dest_skin_cluster(dest_skin_cluster, config_dict)

            LOGGER.info(f'source_geo: {source_geo}')
            LOGGER.info(f'destination_geo: {destination_geo}')
            LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            LOGGER.info(f'self.surface_association:'
                        f' {self.surface_association}')
            LOGGER.info(f'self.influence_association: '
                        f'{self.influence_association}')
            copy_skin(source_geo, destination_geo,
                      component_selection=components, mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)

    def _confirm_skin_cluster_weights_copy(self, source_skin_cluster,
                                           dest_skin_cluster):
        if self.yes_for_all:
            return True
        self.confirm_dialog = ConfirmDialog('You are about to copy skin '
                                            'weights from source '
                                            f'skinCluster:\n'
                                            f'{source_skin_cluster}\nto '
                                            f'destination skinCluster:\n'
                                            f'{dest_skin_cluster}.')
        return self.confirm_dialog.exec_()
    # endregion