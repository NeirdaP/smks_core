"""semantic grouping for everything related to mutation/build operations"""

# Local Imports
#  Attributes
from .core.nodes.attributes.add import add_separator, add_attr
from .core.nodes.attributes.connection_utils import (
    connect_attributes, connect_scales, disconnect_potentially_locked_attrs)
from .core.nodes.attributes.lock_utils import (lock_xform_attributes,
                                               ensure_attribute_is_unlocked,
                                               restore_attribute_lock_state,
                                               lock_item_xforms,
                                               unlock_item_xforms,
                                               restore_attrs_lock_state,
                                               ensure_attrs_are_unlocked,
                                               lock_attributes)
from .core.nodes.attributes.new_attribute_settings_utils import (
    normalize_attribute)
from .core.nodes.attributes.utils import (copy_attributes_values,
                                          add_model_attribute,
                                          ensure_attribute_exists,
                                          set_attribute, set_attr_value_and_dv,
                                          store_reset_data_for_all_attributes,
                                          set_joint_radius,
                                          hide_joint_radius_attribute)
#  Constraints
from .core.nodes.constraint_utils import drive_local_matrix, drive_world_matrix
from .core.nodes.constraints.utils import (aim_constraint, point_constraint,
                                           parent_constraint)
# Dag
from .core.nodes.dag.hierarchy import parent_maya_nodes
from .core.nodes.dag.shapes.color_utils import copy_color_settings
from .core.nodes.dag.shapes.tools import mirror_nurbs_curve
from .core.nodes.dag.transforms.joint_utils import set_joint_draw_style
from .core.nodes.dag.transforms.local_rotation_axes import show_local_axes
from .core.nodes.dag.transforms.utils import (
    set_transform_rotate_orders_display, set_transform_visibility_display,
    set_world_matrix, set_world_position, set_offset_parent_matrix,
    reset_local_transform, set_world_rotation)
from .core.nodes.dag.utils import (create_axes_locator_shape,
                                   set_dag_nod_shape_color)
#  Dg
from .core.nodes.dg.deformers.skin_clusters.utils import (
    set_curve_skin_weights_by_index)
from .core.nodes.dg.display_layers import (ensure_display_layer_exists,
                                           set_display_layer_color)
#  Hierarchy
from .core.nodes.hierarchy_utils import parent_locked_transforms
from .core.nodes.lock_utils import (restore_node_lock_states,
                                    ensure_nodes_are_unlocked)
#  Naming
from .core.nodes.naming.utils import resolve_shape_name
#  Scene
from .core.nodes.scene_utils import ensure_node_exists, ensure_no_cycles
#  Transform
from .core.nodes.transform_utils import parent_dag_nodes
#  Rigging
from .rigging.curve_tools import copy_curve_shape
from .rigging.volume_preservation import add_volume_preservation

__all__ = ["add_attr",
           "add_model_attribute",
           "add_separator",
           "add_volume_preservation",
           "aim_constraint",
           "connect_scales",
           "create_axes_locator_shape",
           "drive_local_matrix",
           "ensure_display_layer_exists",
           "point_constraint",
           "parent_constraint",
           "connect_attributes",
           "copy_attributes_values",
           "copy_color_settings",
           "copy_curve_shape",
           "drive_world_matrix",
           "disconnect_potentially_locked_attrs",
           "ensure_no_cycles",
           "ensure_attribute_exists",
           "ensure_attribute_is_unlocked",
           "ensure_node_exists",
           "ensure_nodes_are_unlocked",
           "ensure_attrs_are_unlocked",
           "hide_joint_radius_attribute",
           "lock_attributes",
           "lock_item_xforms",
           "lock_xform_attributes",
           "mirror_nurbs_curve",
           "normalize_attribute",
           "parent_locked_transforms",
           "parent_maya_nodes",
           "parent_dag_nodes",
           "restore_attribute_lock_state",
           "restore_node_lock_states",
           "reset_local_transform",
           "resolve_shape_name",
           "restore_attrs_lock_state",
           "set_attribute",
           "set_attr_value_and_dv",
           "set_curve_skin_weights_by_index",
           "set_dag_nod_shape_color",
           "set_joint_radius",
           "set_joint_draw_style",
           "set_display_layer_color",
           "set_offset_parent_matrix",
           "set_transform_rotate_orders_display",
           "set_transform_visibility_display",
           "set_world_matrix",
           "set_world_position",
           "set_world_rotation",
           "show_local_axes",
           "store_reset_data_for_all_attributes",
           "unlock_item_xforms",
           ]
