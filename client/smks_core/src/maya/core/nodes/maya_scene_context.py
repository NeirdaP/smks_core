from maya import cmds

# Local Relative Imports
from .dag.shapes.enums import MayaShapeType
from .dag.transforms.enums import MayaXform
from .selection_utils import get_selected_transforms_of_shape_type


class MayaSceneContext:
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @property
    def selected_joint_names(self) -> list[str]:
        return cmds.ls(sl=True, type=MayaXform.JOINT.value)

    @property
    def selected_transform_names(self) -> list[str]:
        return cmds.ls(sl=True, type=MayaXform.TRANSFORM.value)

    @property
    def selected_msh_names(self) -> list[str]:
        return get_selected_transforms_of_shape_type(shape_type=MayaShapeType.MESH)
