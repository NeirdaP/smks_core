from typing import List

from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_selected_anim_controllers)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_locks import (
    get_selected_guide_locks)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.utils import (
    get_selected_guides)
from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_selected_limb_models)


class PymonkMayaFacade:
    """
    Concern: Extends MayaSceneFacade to Pymonk Maya Nodes such as:
    - MayaLimbModels
    - guide nodes
    - etc..
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    # region Properties
    @property
    def selected_limb_models(self):
        return get_selected_limb_models()

    @property
    def selected_guides(self):
        return get_selected_guides()

    @property
    def selected_guide_names(self) -> List[str]:
        return [str(_) for _ in self.selected_guides]

    @property
    def selected_guide_locks(self):
        return get_selected_guide_locks()

    @property
    def anim_controllers(self, recursive=True):
        return get_selected_anim_controllers(recursive=recursive)
    # endregion
