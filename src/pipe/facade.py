from smks_core.src.logging import LOGGER
from smks_core.src.maya.facades.maya_view_facade import MayaViewFacade
from smks_core.src.pipe.config import DataTypesExtension


class MayaPipeFacade:
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._maya_view = MayaViewFacade()
            # cls._root_limb_loader = LazyRootLimbModelsLoader()  # singleton
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    def get_user_skin_file_path(self, starting_directory):
        file_filter = f'*{DataTypesExtension.SKIN}'
        user_choice = self._maya_view.file_dialog(starting_directory,
                                                  file_filter, 1)
        LOGGER.info(f'user_choice: {user_choice}')
        if not user_choice:
            return
        user_file_path = user_choice[0]
        LOGGER.info(f'Returning user_file_path to: {user_file_path}')
