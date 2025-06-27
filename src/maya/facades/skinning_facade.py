import threading
from typing import List

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.exceptions import (DeprecatedDeformerDataError,
                                      NoAllSkinSetMembersError)
from smks_core.src.file.exceptions import FileExtensionError
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.mass_skin_action_report import MassSkinActionReport
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_SKIN_PROXY_SUFFIX)
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.pymel_scene import get_selected_deformables
from smks_core.src.maya.skinning_utils import (import_skin_weights_on_item,
                                               export_skin_weights_from_item,
                                               get_only_skinned_items_and_warn_if_not_all)
from smks_core.src.pipe.config import (SkinAction, DataTypesExtension,
                                       TaskType, DataType, ALL_SKIN_SET)
from smks_core.src.pipe.directories import get_skin_data_directory
from smks_core.src.python.global_progress_notifier import (
    GlobalProgressNotifier)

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
                cls._handlers = set()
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

    @property
    def selected_deformables(self):
        return get_selected_deformables()

    @property
    def deformable_item(self):
        selected_deformables = self.selected_deformables
        return selected_deformables[0] if selected_deformables else None

    @property
    def selected_skinned_items(self):
        return get_only_skinned_items_and_warn_if_not_all(
                self.selected_deformables)

    @property
    def skinned_item(self):
        return self.selected_skinned_items[0]

    def get_skin_proxy_items(self):
        return pm.ls(f'*{self.skin_proxy_suffix}', type='transform')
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
                import_skin_weights_on_item(skin_data_directory, item,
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

        max_value = len(items)
        for i, item in enumerate(items):
            try:
                saved_data = export_skin_weights_from_item(
                        skin_data_directory, item, file_suffix, ext, i,
                        max_value, incremental_export)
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

    def add_handler(self, handler) -> None:
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler (callable): The handler to be added.

        Raises:
            TypeError: If `handler` is not callable.
        """
        if not callable(handler):
            raise TypeError(
                f"Handler must be callable, got {type(handler).__name__}")
        self._handlers.add(handler)

    def run_progress_handlers(self) -> None:
        """Execute all registered handlers."""
        list(map(lambda handler: handler(), self._handlers))
    # endregion

    # region Private Methods
    def _notify_progress(self):
        self._progress.run_progress_handlers()
    # endregion
