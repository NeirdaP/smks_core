import threading
from typing import List

import pymel.core as pm
from pymel.core.nodetypes import Transform, SkinCluster

from smks_core.src.exceptions import (DeprecatedDeformerDataError,
                                      NoAllSkinSetMembersError,
                                      NoSkinClusterError)
from smks_core.src.file.exceptions import FileExtensionError
from smks_core.src.logging import LOGGER
from smks_core.src.logging.mass_skin_action_report import MassSkinActionReport
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_SKIN_PROXY_SUFFIX)
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SurfaceAssociation, InfluenceAssociation)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (
    import_skin_weights_from_file, export_skin_weights_to_file, copy_skin)
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pipe.config import (SkinAction, DataTypesExtension,
                                       TaskType, DataType, ALL_SKIN_SET)
from smks_core.src.pipe.directories import get_skin_data_directory
from smks_core.src.pipe.skinning import get_best_item_file_path
from smks_core.src.python.global_progress_notifier import (
    GlobalProgressNotifier)
from smks_core.src.python.object_types import check_type

_lock = threading.Lock()


class SkinningFacade:
    """
    Concern: Provide a simplified interface to import/export skinWeights:

    """
    _instance = None  # Singleton instance

    def __new__(cls):
        with _lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._progress = GlobalProgressNotifier()
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    # region Properties

    @property
    def all_skin_set(self):
        name = ALL_SKIN_SET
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

    @property
    def skin_proxy_suffix(self):
        return DEFAULT_SKIN_PROXY_SUFFIX

    def get_skin_proxy_items(self):
        return pm.ls(f'*{self.skin_proxy_suffix}', type='transform')
    # endregion

    # region Static Methods
    @staticmethod
    def _import_skin_weights_on_item(skin_data_directory: str, item: Transform,
                                     ext: str, remap_dict=None):
        file_path = get_best_item_file_path(skin_data_directory, item, ext,
                                            increment_state=False)
        import_skin_weights_from_file(item, file_path, remap_dict=remap_dict)

    @staticmethod
    def copy_skin_from_proxy(
            source_skin_proxy, destination_geometries,
            surface_association=SurfaceAssociation.CLOSEST_POINT,
            influence_association: tuple = (InfluenceAssociation.LABEL,
                                            InfluenceAssociation.ONE_TO_ONE),
            mirror: MirrorTuple = None):
        check_type(source_skin_proxy, Transform, 'source_skin_proxy')

        for destination_geo in destination_geometries:
            LOGGER.info(f'Copying skin weights from {source_skin_proxy} to '
                        f'{destination_geo}...')
            copy_skin(source_geo=source_skin_proxy,
                      destination_geo=destination_geo, mirror=mirror,
                      surface_association=surface_association,
                      influence_association=influence_association)

    @staticmethod
    def get_source_skin_cluster(geometry) -> SkinCluster:
        source_skin_cluster = get_skin_cluster(geometry)
        LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
        if not source_skin_cluster:
            raise NoSkinClusterError('Expected a skinned source geometry, '
                                     f'got: {geometry}, deformed by: '
                                     f'{source_skin_cluster}.')
        return source_skin_cluster
    # endregion

    # region Class Methods

    # endregion

    # region Public Methods
    def import_skin_weight_on_items(self, items: List[Transform]):

        if not items:
            raise ValueError(f'Expected items, got: {items}.')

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
                self._notify_progress()

        report.print_final_report()
        # ----------

        LOGGER.info('Successfully imported skin weights.')

    def add_geometries_to_all_skin_set(self, geometries: List[Transform]):
        for geometry in geometries:
            self.all_skin_set.add(geometry)

    def export_skin_weights_from_items(self, items: list,
                                       incremental_export=True,
                                       file_suffix: str=None):
        LOGGER.info(f'Exporting skin weights from items: {items}...')
        if not items:
            raise ValueError(f'Expected items, got: {items}.')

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
                self._notify_progress()
        report.print_final_report(warnings=False)

    def export_all_skin_set_members_skin_weights(self):
        """
        Export skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        all_skin_set_members = self.all_skin_set_members
        if not all_skin_set_members:
            raise NoAllSkinSetMembersError('The all_skin_set is empty. Skin '
                                           'weights export canceled.')
        self.export_skin_weights_from_items(self.all_skin_set_members,
                                            file_suffix='rebuild_backup')
    # endregion

    # region Private Methods
    def _notify_progress(self):
        self._progress.run_progress_handlers()
    # endregion
