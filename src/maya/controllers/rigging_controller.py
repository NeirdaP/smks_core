from typing import List

import pymel.core as pm
from pymel.core.nodetypes import Transform, SkinCluster

from smks_core.src.exceptions import (NoSkinClusterError,
                                      NoAllSkinSetMembersError,
                                      DeprecatedDeformerDataError)
from smks_core.src.file.exceptions import FileExtensionError

from smks_core.src.logging import LOGGER, get_
from smks_core.src.logging.mass_skin_action_report import MassSkinActionReport

from smks_core.src.maya.animation.helpers import mirror_items_attrs
from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_SKIN_PROXY_SUFFIX)
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    InfluenceAssociation, SurfaceAssociation, SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_clusters, get_skin_cluster_config_dict, get_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.pymel import (
    update_dest_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.tools import (
    export_skin_weights_to_file, import_skin_weights_from_file, copy_skin)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.rigging.connections import (select_in_msh,
                                                    select_out_msh,
                                                    connect_meshes)
from smks_core.src.maya.animation.pymel import reset_item_attrs
from smks_core.src.maya.rigging.utils import add_cancel_nulls
from smks_core.src.maya.nodes.dag.hierarchy import add_nulls
from smks_core.src.maya.rigging.squash import create_squash

from smks_core.src.maya.controllers.scene_controller import MayaSceneController


from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.pipe.config import (TaskType, DataType, SkinAction,
                                       DataTypesExtension)
from smks_core.src.pipe.directories import get_skin_data_directory
from smks_core.src.pipe.skinning import get_best_item_file_path
from supa.lib.py_tools.qt.decorators import show_error_dialog
from supa.lib.py_tools.qt.dialogs.confirm_dialog import ConfirmDialog


class MayaRiggingController(MayaSceneController):
    """
    Maya Scene Controller that adds rigging functions such as null creation
    methods.
    """
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def __init__(self):
        super().__init__()
        self._influence_association1 = InfluenceAssociation.LABEL
        self._influence_association2 = InfluenceAssociation.NAME
        self._influence_association3 = InfluenceAssociation.ONE_TO_ONE
        self._surface_association = SurfaceAssociation.CLOSEST_COMPONENT
        self._yes_for_all = True

    @property
    def yes_for_all(self):
        return self._yes_for_all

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
    def influence_association(self):
        return tuple([_ for _ in (
        self.influence_association1, self.influence_association2,
        self.influence_association3) if _])

    @property
    def surface_association(self):
        return self._surface_association

    @staticmethod
    def is_skinned(item):
        if get_skin_clusters(item) is None:
            raise NoSkinClusterError(f'Item \'{item}\' is not deformed by any '
                                     f'skinCluster.')

    def export_skin_weights_from_items(self, items: list,
                                       incremental_export=True,
                                       file_suffix: str=None):
        # _mass_skin_action(selected_skinned_items, SkinAction.EXPORT)
        # ----------
        assert items, f'Expected items, got: {items}.'
        LOGGER.info(f'Exporting skin weights from items: {items}...')

        skin_data_directory = get_skin_data_directory(TaskType.RIG,
                                                      DataType.SKIN)
        action = SkinAction.EXPORT
        ext = DataTypesExtension.SKIN

        report = MassSkinActionReport(action, len(items))
        LOGGER.info(f'skin_data_directory: {skin_data_directory}...')

        def get_status(item, progress, max_value, file_path):
            return (f'Exporting skin weights\n'
                    f'item {progress}/{max_value}: {item}\n'
                    f'file_path: {file_path}')

        max_value = len(items)
        for i, item in enumerate(items):
            LOGGER.info(f'incremental_export: {incremental_export}...')
            file_path = get_best_item_file_path(
                    skin_data_directory, item, ext,
                    increment_state=incremental_export,
                    file_suffix=file_suffix)
            LOGGER.info(f'file_path: {file_path}...')

            pm.progressWindow(edit=True, progress=i,
                              status=get_status(item, i, max_value, file_path))
            try:
                saved_data = export_skin_weights_to_file(item, file_path)
                report.add_success(saved_data)
            except Exception as e:
                report.add_warning(e)
            finally:
                self.run_progress_handlers()
        report.print_final_report(warnings=False)

    @staticmethod
    def _import_skin_weights_on_item(skin_data_directory: str, item: Transform,
                                     ext: str, remap_dict=None):
        file_path = get_best_item_file_path(skin_data_directory, item, ext,
                                            increment_state=False)
        import_skin_weights_from_file(item, file_path, remap_dict=remap_dict)

    def import_skin_weight_on_items(self, items: list):

        # ----------
        assert items, f'Expected items, got: {items}.'
        skin_data_directory = get_skin_data_directory(TaskType.RIG,
                                                      DataType.SKIN)
        ext = DataTypesExtension.SKIN

        action = SkinAction.IMPORT
        # skin_function = get_function_from_skin_action(action)

        report = MassSkinActionReport(action, len(items))
        for item in items:
            LOGGER.info(f'importing skin weights on item {item}')
            # placeholder file path, not the actual one.
            fake_file_path = f'{skin_data_directory}.{item}.{ext}.'
            try:
                self._import_skin_weights_on_item(skin_data_directory, item,
                                                  ext)
                success_message = (item, fake_file_path)
                report.add_success(success_message)

            except (NameError, FileNotFoundError, IndexError,
                    FileExtensionError, DeprecatedDeformerDataError) as e:
                report.add_exception(item, fake_file_path, str(e))
                LOGGER.error(str(e))
            except Exception as e:
                report.add_exception(item, fake_file_path, str(e))
                LOGGER.error(str(e))
            finally:
                self.run_progress_handlers()

        report.print_final_report()
        # ----------

        LOGGER.info('Successfully imported skin weights.')

    @classmethod
    def sort_skinned_and_non_skinned_items(cls, items: list) -> tuple:
        """
        Filter given items list to return only those whose shapes are directly
        deformed by a skinCluster node.
        :param items: input items list.
        :type items: list
        :return: list of items deformed by a skinCluster.
        :rtype: list
        """
        skinned_items = []
        non_skinned_items = []
        LOGGER.info(f'items: {items}')
        for item in items:
            try:
                cls.is_skinned(item)
                skinned_items.append(item)
            except NoSkinClusterError:
                non_skinned_items.append(item)

        LOGGER.info(f'skinned_items: {skinned_items}')
        LOGGER.info(f'non_skinned_items: {non_skinned_items}')
        return skinned_items, non_skinned_items

    @classmethod
    def get_only_skinned_items(cls, items) -> list:
        """
        Filter given items list to return only those who's shapes are directly
        deformed by a skinCluster node.
        Args:
            items: input items list.

        Returns:
            list of items deformed by a skinCluster.
        """
        skinned, non_skinned = cls.sort_skinned_and_non_skinned_items(items)
        # LOGGER.info(f'skinned: {skinned}')
        # LOGGER.info(f'non_skinned: {non_skinned}')
        return skinned

    @property
    def skin_proxy_suffix(self):
        return DEFAULT_SKIN_PROXY_SUFFIX

    @property
    def deformable_item(self):
        selected_deformables = self.selected_deformables
        return selected_deformables[0] if selected_deformables else ''

    @property
    def selected_skinned_items(self):
        return self.get_only_skinned_items(self.selected_deformables)

    @property
    def skinned_item(self):
        skinned_item = self.get_only_skinned_items([self.deformable_item, ])[0]
        LOGGER.info(f'skinned_item: {skinned_item}')
        return skinned_item

    def get_skin_proxy_items(self):
        return pm.ls(f'*{self.skin_proxy_suffix}', type='transform')

    def create_nulls(self):
        """Create nulls above selected transforms."""
        selected_transforms = self.selected_transforms
        nulls = add_nulls(selected_transforms)
        LOGGER.info(f"Created {len(nulls)} null{plural(nulls)} from"
                    f" {len(selected_transforms)} selected transforms.")
        self.select_items(selected_transforms)

    def create_cancel_nulls(self):
        """
        Create cancel nulls, that nullifies the item's transformation above
        selected transforms.
        """
        selected_transforms = self.selected_transforms
        nulls = add_cancel_nulls(selected_transforms)
        LOGGER.info(f"Created {len(nulls)} cancel_null"
                    f"{plural(nulls)} from "
                    f"{len(selected_transforms)} selected_transforms")
        self.select_items(selected_transforms)

    def add_squash(self):
        """Add Squash controller above selected item."""
        for transform in self.selected_transforms:
            create_squash(transform)

    @staticmethod
    @undoable
    def reset_anim_controller(anim_controller):
        reset_item_attrs(anim_controller)

    @staticmethod
    @undoable
    def mirror_anim_controllers(anim_controllers):
        mirror_items_attrs(anim_controllers)

    @staticmethod
    @undoable
    def point_switch_anim_controller(anim_controller, index):
        matrix = pm.xform(anim_controller, q=True, ws=True, matrix=True)
        anim_controller.point_leader.set(index)
        pm.xform(anim_controller, ws=True, matrix=matrix)

    @property
    def all_skin_set(self):
        name = 'all_skin_set'
        try:
            return pm.PyNode(name)
        except pm.MayaNodeError as e:
            return dg_node(MayaDgType.OBJECT_SET, name)

    @property
    def all_skin_set_members(self) -> list:
        """
        Returns:
            List of all geometries that are members of the all_skin_set.
        """
        return self.all_skin_set.members()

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

    def add_geometries_to_all_skin_set(self, geometries):
        for geometry in geometries:
            self.all_skin_set.add(geometry)

    def export_all_skin_set_members_skin_weights(self):
        """
        Export skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        all_skin_set_members = self.all_skin_set_members
        if not all_skin_set_members:
            raise NoAllSkinSetMembersError('The all_skin_set is empty. Skin '
                                           'weights export canceled.')
        self.export_skin_weights_from_items(self.all_skin_set_members,
                                            file_suffix='rebuild_backup')

    def export_skin_weights_from_selected(self):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        items = self.selected_skinned_items
        self.export_skin_weights_from_items(items)
        self.add_geometries_to_all_skin_set(items)
        self.select_items(items)

    def import_skin_weight_on_selected(self):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        items = self.selected_skinned_items
        self.import_skin_weight_on_items(items)
        # self.add_geometries_to_all_skin_set(self.selected_skinned_items)
        self.select_items(items)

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

    @undoable
    def _skin_action(
            self,
            source_skin_cluster: SkinCluster,
            dest_skin_cluster: SkinCluster,
            source_geo: Transform,
            destination_geo: Transform,
            components: List=None,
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
                      component_selection=components,
                      mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)

    @show_error_dialog
    def copy_skin(self):
        """
        Copy Skin.

        Select destination items and a source item last.
        """
        LOGGER.info('running copy_skin...')
        selected_deformables = self.selected_deformables
        source_item = selected_deformables.pop(-1)
        LOGGER.info(f'source_item: {source_item}')

        source_skin_cluster = get_skin_cluster(source_item)
        LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
        if not source_skin_cluster:
            raise NoSkinClusterError('Expected a skinned source geometry, '
                                     f'got: {source_item}, deformed by: '
                                     f'{source_skin_cluster}.')

        destination_geos = selected_deformables
        LOGGER.info(f'destination_geos: {destination_geos}')
        for destination_geo in destination_geos:

            dest_skin_cluster = get_skin_cluster(destination_geo)
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            self._skin_action(source_skin_cluster=source_skin_cluster,
                              dest_skin_cluster=dest_skin_cluster,
                              source_geo=source_item,
                              destination_geo=destination_geo,
                              mirror=None)

    def copy_skin_from_proxy(self, source_skin_proxy,
                             mirror: MirrorTuple=None):
        assert isinstance(source_skin_proxy, pm.nt.Transform), (
            f'Expected a transform node, got: {source_skin_proxy}')
        selected_deformables = self.selected_deformables

        for destination_geo in selected_deformables:
            LOGGER.info(f'Copying skin weights from {source_skin_proxy} to '
                        f'{destination_geo}...')
            copy_skin(source_geo=source_skin_proxy,
                      destination_geo=destination_geo,
                      mirror=mirror,
                      surface_association=self.surface_association,
                      influence_association=self.influence_association)
