from maya import cmds

# Local Relative Imports
from .dag.transforms.enums import MayaXform


class MayaSceneContext:
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def selected_joint_names(self) -> list[str]:
        return cmds.ls(sl=True, type=MayaXform.JOINT.value)
