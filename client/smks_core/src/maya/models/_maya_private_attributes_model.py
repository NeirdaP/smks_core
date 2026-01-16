from typing import List, Optional

from pymel.core.nodetypes import Transform

from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.smks_utils.maths import Vector3


class MayaPrivateAttributesModel:
    """
    Concern: Hold all private attributes necessary for the RiggingDialogModel
    """
    def __init__(self):
        # bool
        self._auto_parent: bool = True
        self._auto_orient: bool = True
        self._auto_rig: bool = True
        self._auto_color: bool = True
        self._auto_scale: bool = True
        self._auto_skin: bool = True
        self._add_nulls: bool = True
        self._cancel_null: bool = False
        self._auto_show_local_axes: bool = True
        self._replace_shape: bool = True
        self._check_export_items: bool = True
        self._auto_skin_ffd: bool = False
        self._outliner_color_state: bool = False

        # rivet settings
        self.check_twist: bool = True
        self.delete_tmp_curves: bool = True

        # int
        self._mirror_plane_index: int = 0
        self._joints_amount: int = 0
        self._loops_select_index = 0  # used with _loops for check by selection
        self._ups_select_index = 0  # used with _ups for check by selection

        # float
        self._scale: float = 1.0
        self._joints_radius: float = 1.0

        # str
        self._rivet_suffix: str = 'rivet'
        self._base_name: str = ''
        self._ref_position_item: Optional[Transform] = None
        self._ref_item: Optional[str] = None
        self._up_object: Optional[str] = None

        self._non_linear_deform_handle: Optional[Transform] = None
        self._non_linear_attribute_holder_proxy: Optional[Transform] = None

        # list
        self._center_selection_seq: List = []
        self._ups_selection_seq: List = []
        self._items_to_snap: List = []
        self._edges: List = []
        self._loops: List = []
        self._ups: List = []

        # Vector3
        self._aim_axis: Vector3 = Vector3(0, 1, 0)  # Y
        self._up_axis: Vector3 = Vector3(0, 0, 1)  # Z
        self._mirror_plane: Optional[Vector3] = None  # None
        self._auto_up_axis: Vector3 = Vector3(0, 0, 1)  # Z
        self._right_to_left_axis: Vector3 = Vector3(1, 0, 0)  # X
        self._shape_scale: Vector3 = Vector3(1, 1, 1)  # None
        self._ffd_right_to_left_axis: Vector3 = Vector3(1, 0, 0)  # X

        # Custom Data types
        self._transform_type: MayaXform = MayaXform.TRANSFORM
        self._shape_type: Optional[MayaShapeType] = None
        self._shape_preset: ShapePreset = ShapePreset.CIRCLE
        self._rig_mode: RigModeName = RigModeName.HIERARCHY
        self._ui_naming_convention_name: NamingConventionName = (
            NamingConventionName.SUPAMONKS)


