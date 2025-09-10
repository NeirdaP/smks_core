"""Rigging Panel Model."""
from pathlib import Path
from typing import List

import pymel.core as pm
from maya import cmds
from pymel.core.nodetypes import Transform, SkinCluster, Joint

# TODO - improve encapsulation by not importing from pymonk in smks_core
from pymonk.src.core.maya.builders.rig_builders.skin_proxy_builder import (
    SkinProxyRigBuilder)

from smks_core.api.remap_dialog._facade import RemapFacade
from smks_core.src.exceptions import SelectionError, MissingInfluencesError
from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.connections import (
    get_connected_elements)
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.constants import (
    OPTIONAL_INFLUENCE_ASSOCIATIONS)
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    InfluenceAssociation, SurfaceAssociation, SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster, get_skin_cluster_config_dict)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.pymel import (
    update_dest_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    create_unique_skin_cluster_duplicate, add_skin_cluster_to_geometry,
    import_skin_weights_from_file, copy_skin)
from smks_core.src.api import export_skin_weights_to_file
from smks_core.src.maya.nodes.naming.utils import get_base_name
from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.maya.scene._selection import get_selected_deformables
# from smks_core.src.maya.pymel_scene import get_selected_deformables
from smks_core.src.maya.skinning_utils import (get_source_skin_cluster,
                                               confirm_skin_cluster_weights_copy)
from smks_core.src.files.versionning import increment_file_path
from smks_core.src.python.object_types import check_type
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.blocks.create_skin_proxy_widget import (
    SkinProxyNameInputDialog)


class SkinViewModel:
    """
    TODO - Move in smks_core as it is shared between Pymonk and SkinningPanel
    """
    def __init__(self):
        super().__init__()
        self._influence_association1 = InfluenceAssociation.LABEL
        self._influence_association2 = InfluenceAssociation.NAME
        self._influence_association3 = InfluenceAssociation.ONE_TO_ONE

        self._surface_association = SurfaceAssociation.CLOSEST_POINT

        self._yes_for_all = True

        self._pre_inter = 0
        self._post_inter = 0

        self._increment = None
        self._file_path = None  # import export file path

        self._destination_components = None

        self._source_skin_clusters: List[SkinCluster] = None
        self._selected_source_skin_cluster: SkinCluster = None

        self._destination_skin_clusters: List[SkinCluster] = None
        self._selected_destination_skin_cluster: SkinCluster = None

        self._source_item: Transform = None

        self._selected_items: List = None
        self._selected_limb_models: Joint = None

        self._selected_joints: List[Joint] = None
        self._dest_geometry: Transform = None
        self._dest_skin_clusters: List[SkinCluster] = None  #
        # _destination_skin_clusters?

        # why is it different from _skin_cluster_geometry? TODO - remove one?
        # self._skinned_item = None

        # why is it different from _skinned_item? TODO - remove one?
        # self._deformable_item = None

        # why is it different from _skinned_item? TODO - remove one?
        self._skin_cluster_geometry = None

    @property
    def influence_association1(self):
        return self._influence_association1

    @property
    def influence_association2(self):
        return self._influence_association2

    @property
    def influence_association3(self):
        return self._influence_association3

    @property
    def influence_association_choices(self):
        return OPTIONAL_INFLUENCE_ASSOCIATIONS

    @property
    def influence_association1_index(self):
        return OPTIONAL_INFLUENCE_ASSOCIATIONS.index(
                self._influence_association1)

    @property
    def influence_association2_index(self):
        return OPTIONAL_INFLUENCE_ASSOCIATIONS.index(
                self._influence_association2)

    @property
    def influence_association3_index(self):
        return OPTIONAL_INFLUENCE_ASSOCIATIONS.index(
                self._influence_association3)

    @property
    def influence_association(self):
        return tuple([_ for _ in (
            self._influence_association1, self._influence_association2,
            self._influence_association3) if _])

    @property
    def surface_association(self):
        return self._surface_association

    @property
    def file_export_path(self):
        if self._increment:
            incremented_file_path = increment_file_path(self._file_path,
                                                        file_suffix=None)
            return incremented_file_path
        else:
            return self._file_path

    @property
    def scene_type(self):
        return 'skin'

    @property
    def version(self):
        return 'last'

    @property
    def file_path(self):
        return self._file_path

    @property
    def pre_inter(self):
        return self._pre_inter

    @property
    def post_inter(self):
        return self._post_inter

    @property
    def dest_geometry(self):
        return self._dest_geometry

    @property
    def dest_skin_clusters(self):
        return self._dest_skin_clusters

    @property
    def destination_components(self):
        return self._destination_components

    @property
    def source_item(self):
        return self._source_item

    @property
    def source_skin_clusters(self):
        return self._source_skin_clusters

    @property
    def selected_source_skin_cluster(self):
        return self._selected_source_skin_cluster

    @property
    def selected_destination_skin_cluster(self):
        return self._selected_destination_skin_cluster

    def set_surface_association(self, text: str):
        check_type(text, str, 'surface_association text')
        LOGGER.info(f'text: {text}')
        self._surface_association = text
        LOGGER.info(f'self.surface_association: {self.surface_association}')

    def set_influence_association1(self, index: int):
        self._influence_association1 = OPTIONAL_INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association1: '
                    f'{self._influence_association1}')

    def set_influence_association2(self, index: int):
        self._influence_association2 = OPTIONAL_INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association2: '
                    f'{self._influence_association2}')

    def set_influence_association3(self, index: int):
        LOGGER.info(f'index: {index}')
        self._influence_association3 = OPTIONAL_INFLUENCE_ASSOCIATIONS[index]
        LOGGER.info(f'self.influence_association3: '
                    f'{self._influence_association3}')

    def set_dest_geometry(self, geometry):
        self._dest_geometry = geometry

    def set_dest_skin_clusters(self, skin_clusters):
        self._dest_skin_clusters = skin_clusters

    def copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        LOGGER.info('running copy_skin...')

        LOGGER.info(f'ls: {cmds.ls(orderedSelection=True)}')
        selected_deformables: List[str] = get_selected_deformables(
                ordered_selection=True)
        LOGGER.info(f'selected_deformables: {selected_deformables}')
        if not selected_deformables:
            raise SelectionError('Expected at least 2 deformable items '
                                 f'selected, got: {selected_deformables}.')

        source_item = selected_deformables.pop(-1)
        LOGGER.info(f'source_item: {source_item} (type: {type(source_item)})')
        shapes = cmds.listRelatives(source_item, c=True, s=True,
                                    noIntermediate=True)
        LOGGER.info(f'shapes: {shapes}')

        destination_geos = selected_deformables
        source_skin_cluster = get_source_skin_cluster(source_item)

        LOGGER.info(f'destination_geos: {destination_geos}')
        for destination_geo in destination_geos:
            dest_skin_cluster = get_skin_cluster(destination_geo)
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            self._skin_action(source_skin_cluster=source_skin_cluster,
                              dest_skin_cluster=dest_skin_cluster,
                              source_geo=source_item,
                              destination_geo=destination_geo, mirror=None)

    def create_skin_proxy(self):
        """
        TODO - Debug
        Create a skin proxy from the selected joints.
        """
        selected_items = self._selected_items
        selected_limb_models = self._selected_limb_models

        # plural = 's' * (len(selected_items) > 1)
        plural(selected_items)

        name = get_base_name(selected_items[0])
        my_instance = SkinProxyNameInputDialog(name)
        if my_instance.exec_():
            for pymel_limb in selected_limb_models:
                limb_settings = self.get_limb_settings_from_pymel_limb(
                    pymel_limb)
                skin_proxy_builder = SkinProxyRigBuilder(pymel_limb,
                                                         limb_settings)
                skin_proxy_builder.items = get_connected_elements(
                        'skin_joints')
                skin_proxy_builder.pre_inter = self._pre_inter
                skin_proxy_builder.post_inter = self._post_inter
                skin_proxy_builder.name = my_instance.textValue()

                skin_proxy_builder.build()

    def create_unique_skin_cluster_duplicate(self):
        LOGGER.info(f'self.source_item: {self._source_item}')
        LOGGER.info(f'self.selected_source_skin_cluster: '
                    f'{self._selected_source_skin_cluster}')
        create_unique_skin_cluster_duplicate(
                self._source_item, self._selected_source_skin_cluster)

    def create_new_dest_skin_cluster(self):
        selected_joints = self._selected_joints
        if not selected_joints:
            raise SelectionError('Please select at least on joint to bind a '
                                 'new SkinCluster to destination geometry.')
        add_skin_cluster_to_geometry(self._dest_geometry,
                                     self._selected_joints)

    def set_skin_cluster_geometry(self, geometry):
        """Get skin file path for export."""
        self._skin_cluster_geometry = geometry
        LOGGER.info(f'geometry: {geometry}')
        assert geometry, (f'Expected geometry, got: {geometry} of type: '
                          f'{type(geometry)}.')

    def set_ie_file_path(self, file_path: Path):
        self._file_path = file_path

    def import_skin(self):
        """
        Import skin weights from Json file located at "Import / Export file
        path" onto selected "Single Item" deformer history. A skinCluster node
        will be created for it if none deforms it yet.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        remap_dict = None
        LOGGER.info(f'self._skin_cluster_geometry: '
                    f'{self._skin_cluster_geometry}')

        item = self._skin_cluster_geometry
        file_path = self._file_path

        if not item:
            raise ValueError(f'Expected an item, got: {item}')

        if not file_path:
            raise ValueError(f'Expected a file_path, got: {file_path}')

        try:
            assert pm.PyNode(item)
            LOGGER.info(f'item: {item}')
            LOGGER.info(f'file_path: {file_path}')
            LOGGER.info(f'remap_dict: {None}')
            import_skin_weights_from_file(item, file_path, remap_dict=None)
        except MissingInfluencesError as e:
            facade = RemapFacade(e)
            remap_dict = facade.remap_missing_influences()
            LOGGER.info(f'_remap_dict: {remap_dict}')
            if not remap_dict:
                LOGGER.error(f'Expected a remap_dict for missing influences, '
                             f'got: {remap_dict}')
                return e

            LOGGER.info(f'_remap_dict: {remap_dict}')
            import_skin_weights_from_file(item, file_path,
                                          remap_dict=remap_dict)

    @measure_elapsed_time
    def export_skin(self):
        skinned_item = self._export_skin_weights()
        select_items((skinned_item, ))
        # self.set_skin_cluster_geometry(skin_cluster_geometry)
        self.set_skin_cluster_geometry(skinned_item)
        LOGGER.info('Successfully exported skin.')
    # endregion

    # region Private Methods
    def _import_skin(self, file_path=None):
        """Import Skin Weights."""
        if not file_path:
            file_path = self._file_path
        import_skin_weights_from_file(self._skin_cluster_geometry, file_path)

    def _export_skin_weights(self):
        # skin_cluster_geometry = self._skin_cluster_geometry
        # skin_cluster_geometries = (skin_cluster_geometry,)
        skinned_item = self._skin_cluster_geometry
        export_skin_weights_to_file(skinned_item, self.file_export_path)
        return skinned_item

    def _restore_skin(self, file_path=None):
        """Apply skin data from selected skin backup null item."""
        if not file_path:
            file_path = self._file_path
        import_skin_weights_from_file(self._skin_cluster_geometry, file_path)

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

        # get user consent
        if not self._yes_for_all:
            if not confirm_skin_cluster_weights_copy(source_skin_cluster,
                                                     dest_skin_cluster):
                return

        update_dest_skin_cluster(dest_skin_cluster, config_dict)

        LOGGER.info(f'source_geo: {source_geo}')
        LOGGER.info(f'destination_geo: {destination_geo}')
        LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
        LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
        LOGGER.info(f'self.surface_association:'
                    f' {self.surface_association}')
        LOGGER.info(f'self.influence_association: '
                    f'{self.influence_association}')
        copy_skin(source_geo, destination_geo, component_selection=components,
                  mirror=mirror, surface_association=self.surface_association,
                  influence_association=self.influence_association)

    def _mass_skin_action(self, mirror=None):
        for destination_item in self._destination_components:
            self._skin_action(self._selected_source_skin_cluster,
                              self._selected_destination_skin_cluster,
                              self._source_item,
                              destination_item,
                              mirror=mirror)

    def mirror_skin(self):
        """
        Mirror Skin.

        Select destination items and a source item last.
        """
        mirror = MirrorTuple(search='l_', replace='r_')
        self._mass_skin_action(mirror=mirror)
    # endregion