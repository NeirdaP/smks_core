# Core - Utils
from smks_core.src.smks_utils.python.dicts import print_dict
from smks_core.src.smks_utils.python import check_type

# Core - Pymel
from smks_core.src.pymel.ui.maya_pymel_scene_context import MayaPymelSceneContext

# Local Relative Imports
from ._checks import remap_dict_is_valid


class RemapModel:
    def __init__(self, missing_influences):
        self._missing_influences = missing_influences
        self._remap_dict = None
        self._maya_scene = MayaPymelSceneContext()

    @property
    def missing_influences(self) -> list:
        return self._missing_influences

    @property
    def candidates(self) -> list:
        return [_.longName() for _ in self._maya_scene.scene_joints if
                _.endswith('_skin')]

    @property
    def remap_dict(self) -> dict[str, str]:
        return self._remap_dict

    def validate_remap_dict(self, remap_dict: dict[str, str]):
        print_dict(remap_dict, 'remap_dict', separator='>')
        check_type(remap_dict, dict, 'remap_dict')
        remap_dict_is_valid(remap_dict, self.missing_influences)

    def set_remap_dict(self, remap_dict: dict[str, str]):
        self.validate_remap_dict(remap_dict)
        self._remap_dict = remap_dict
