from typing import List, Optional


from smks_core.src.logging import LOGGER

from smks_core.src.maya.naming_conventions.enums import NamingConventionName

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName

from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type

from smks_core.src.maya.models.maya_read_only_model import MayaReadOnlyModel


class MayaSettableModel(MayaReadOnlyModel):
    def set_transform_type(self, transform_type: Optional[MayaXform]):
        self._transform_type = transform_type

    def set_shape_type(self, shape_type: Optional[MayaShapeType]):
        self._shape_type = shape_type

    def set_shape_preset(self, shape_preset: ShapePreset):
        self._shape_preset = shape_preset

    def set_aim_axis(self, aim_axis: Vector3):
        self._aim_axis = aim_axis

    def set_up_axis(self, up_axis: Vector3):
        self._up_axis = up_axis

    def set_rig_mode(self, rig_mode: RigModeName):
        LOGGER.info(f'Setting rig_mode: {rig_mode}')
        check_type(rig_mode, RigModeName)
        LOGGER.info(f'rig_mode: {rig_mode}')
        self._rig_mode = rig_mode

    def set_joints_amount(self, joints_amount: str):
        check_type(joints_amount, str, 'joints_amount')
        self._joints_amount = int(joints_amount)

    def set_ref_item(self, ref_item: str):
        LOGGER.info(f'Setting ref_item: {ref_item}')
        self._item_ref_position = ref_item

    def set_edges(self, edges):
        if not edges:
            raise ValueError(f'Expected edges, got: {edges}')
        if not len(edges) == 2:
            raise ValueError(f'Expected exactly 2 edges, got: {edges}')
        self._edges = edges

    def set_ui_naming_convention_name(
            self, ui_naming_convention_name: NamingConventionName):
        self._ui_naming_convention_name = ui_naming_convention_name

    def set_scale(self, value: float):
        self._scale = -1 if self._auto_scale else value

    def set_auto_scale(self, state: bool):
        self._auto_scale = state

    def set_right_to_left_axis(self, right_to_left_axis: Vector3):
        self._right_to_left_axis = right_to_left_axis

    def set_reverse_axis_combo_box(self, axis: str):
        """
        Unused (To Remove or use later?)
        Args:
            axis:
        """
        if axis == 'X':
            self._shape_scale = (-1, 1, 1)
        elif axis == 'Y':
            self._shape_scale = (1, -1, 1)
        elif axis == 'Z':
            self._shape_scale = (1, 1, -1)
        else:
            self._shape_scale = (1, 1, 1)

    def set_auto_up_axis(self, auto_up_axis: Vector3):
        self._auto_up_axis = auto_up_axis

    def set_replace_shape(self, state):
        self._replace_shape = state

    def set_snap_targets(self, snap_targets: List):
        self._snap_targets = snap_targets

    def set_show_local_axes(self, state):
        self._show_local_axes = state

    def set_auto_parent(self, state):
        self._auto_parent = state

    def set_auto_orient(self, state):
        self._auto_orient = state

    def set_auto_rig(self, state):
        self._auto_rig = state

    def set_auto_color(self, state):
        self._auto_color = state

    def set_auto_skin_ffd(self, value):
        self._auto_skin_ffd = value

    def set_ffd_right_to_left_axis(self, value):
        self._ffd_right_to_left_axis = value
