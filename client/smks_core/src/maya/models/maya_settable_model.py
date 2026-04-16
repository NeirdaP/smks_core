from __future__ import annotations

# Pymel
from pymel.core.nodetypes import Transform

# Core
# ----Utils
from smks_core.src.smks_utils.logging import LOGGER, print_list
from smks_core.src.smks_utils.maths import Vector3, AXES_VEC
from smks_core.src.smks_utils.python import check_type

# Core
# ----Maya
from smks_core.src.maya.models.maya_read_only_model import MayaReadOnlyModel

from smks_core.src.maya.naming_conventions.enums import NamingConventionName

from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.enums import RigModeName


class MayaSettableModel(MayaReadOnlyModel):
    def set_transform_type(self, transform_type: MayaXform | None):
        if transform_type is not None:
            check_type(transform_type, MayaXform, 'transform_type')
        self._transform_type = transform_type
        LOGGER.info(f'self.transform_type: {self.transform_type}')

    def set_shape_type(self, shape_type: MayaShapeType | None):
        if shape_type is not None:
            check_type(shape_type, MayaShapeType, 'shape_type')
        self._shape_type = shape_type
        LOGGER.info(f'self.shape_type: {self.shape_type}')

    def set_shape_preset(self, shape_preset: ShapePreset):
        check_type(shape_preset, ShapePreset, 'shape_preset')
        self._shape_preset = shape_preset
        LOGGER.info(f'self.shape_preset: {self.shape_preset}')

    def set_aim_axis(self, aim_axis: Vector3):
        check_type(aim_axis, Vector3, 'aim_axis')
        self._aim_axis = aim_axis
        LOGGER.info(f'self.aim_axis: {self.aim_axis}')

    def set_up_axis(self, up_axis: Vector3):
        check_type(up_axis, Vector3, 'up_axis')
        self._up_axis = up_axis
        LOGGER.info(f'self.up_axis: {self.up_axis}')

    def set_rig_mode(self, rig_mode: RigModeName):
        check_type(rig_mode, RigModeName, 'rig_mode')
        self._rig_mode = rig_mode
        LOGGER.info(f'self.rig_mode: {self.rig_mode}')

    def set_joints_amount(self, joints_amount: int):
        if not isinstance(joints_amount, int):
            raise ValueError(f"Expected an integer joint amount, "
                             f"got: {joints_amount=} of type: "
                             f"{type(joints_amount).__name__}")
        self._joints_amount = int(joints_amount)
        LOGGER.info(f'self.joints_amount: {self.joints_amount}')

    def set_ref_item(self, ref_item: Transform):
        LOGGER.info(f'Setting ref_item: {ref_item}')
        self._ref_position_item = ref_item
        LOGGER.info(f'self.ref_position_item: {self.ref_position_item}')

    def set_cancel_null(self, state: bool):
        check_type(state, bool, 'state')
        self._cancel_null = state

    def set_outliner_color_state(self, state: bool):
        LOGGER.info(f'Setting outliner_color state: {state}')
        self._outliner_color_state = state

    def set_edges(self, edges):
        if not edges:
            raise ValueError(f'Expected edges, got: {edges}')
        if not len(edges) == 2:
            raise ValueError(f'Expected exactly 2 edges, got: {edges}')
        self._edges = edges
        LOGGER.info(f'self.edges: {self.edges}')

    def set_ui_naming_convention_name(
            self, ui_naming_convention_name: NamingConventionName):
        self._ui_naming_convention_name = ui_naming_convention_name
        LOGGER.info(f'self.ui_naming_convention_name: '
                    f'{self.ui_naming_convention_name}')

    def set_scale(self, value: float):
        self._scale = -1 if self._auto_scale else value
        LOGGER.info(f'self.scale: {self.scale}')

    def set_auto_scale(self, state: bool):
        self._auto_scale = state
        LOGGER.info(f'self.auto_scale: {self.auto_scale}')

    def set_mirror_plane_index(self, index: int):
        self._mirror_plane_index = index
        LOGGER.info(f'self._mirror_plane_index: {self._mirror_plane_index}')

        if index == -1:
            self._mirror_plane = None
        else:
            self._mirror_plane = AXES_VEC[index]
        # self._mirror_plane = OPTIONAL_AXES_VEC[index]
        LOGGER.info(f'self._mirror_plane: {self._mirror_plane}')

    def set_right_to_left_axis(self, right_to_left_axis: Vector3):
        self._right_to_left_axis = right_to_left_axis
        LOGGER.info(f'self.right_to_left_axis: {self.right_to_left_axis}')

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

    def set_items_to_snap(self, items_to_snap: list):
        self._items_to_snap = items_to_snap
        LOGGER.info(f"{self._items_to_snap=}")

    def set_auto_show_local_axes(self, state):
        self._auto_show_local_axes = state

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

    def add_loop(self, components_list: list[str]):
        """Add a new loop (list of maya components such as vertices)"""
        self._loops.append(components_list)
        print_list(self._loops, 'loops')
        return len(self._loops)

    def remove_last_loop(self):
        """Delete last appended loop"""
        del(self._loops[-1])
        print_list(self._loops, 'loops')
        return len(self._loops)

    def reset_loops(self):
        self._loops.clear()
        print_list(self._loops, 'loops')
        return len(self._loops)

    def add_up(self, components_list: list[str]):
        """Add a new up (list of maya components such as vertices)"""
        self._ups.append(components_list)
        print_list(self._ups, 'ups')
        return len(self._ups)

    def remove_last_up(self):
        del(self._ups[-1])
        print_list(self._ups, 'ups')
        return len(self._ups)

    def reset_ups(self):
        self._ups.clear()
        print_list(self._ups, 'ups')
        return len(self._ups)

    def reset_loop_select_index(self):
        self._loops_select_index = 0
        return self._loops_select_index

    def reset_up_select_index(self):
        self._ups_select_index = 0
        return self._ups_select_index

    def increment_loops_select_index(self):
        index = int(self._loops_select_index)
        index += 1
        if index in range(len(self.loops)):
            self._loops_select_index = index
        else:
            self._loops_select_index = 0
        return self._loops_select_index

    def increment_ups_select_index(self):
        index = int(self._ups_select_index)
        index += 1
        if index in range(len(self._ups)):
            self._ups_select_index = index
        else:
            self._ups_select_index = 0
        return self._ups_select_index

    def set_non_linear_deform_handle(self, transform: Transform):
        check_type(transform, Transform, 'transform')
        self._non_linear_deform_handle = transform

    def set_non_linear_attribute_holder_proxy(self, transform: Transform):
        check_type(transform, Transform, 'transform')
        self._non_linear_attribute_holder_proxy = transform
