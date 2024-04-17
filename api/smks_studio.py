from smks_core.maya.surfacing.shading import (
    get_shaders_from_objects,
    get_shaders_assignations,
    assign_shader,
    assign_from_baked_assignations,
    get_shaders_from_shading_node,
    get_shading_group_from_shader)

from smks_core.maya.shaders import get_assigned_shaders

from smks_core.maya.animation import remove_all_anim_curves

from smks_core.maya.cameras import create_default_camera

from smks_core.maya.bounding_boxes import get_node_dimensions

from smks_core.maya.attributes.connections import get_available_attr_from_multi

from smks_core.maya.axes import ALL_AXES

from smks_core.maya.shapes import get_children_shapes

from smks_core.maya import dependencies_of

from smks_core.maya.rigging.cam import rig_cams

from smks_core.maya.rigging.actor import actorize

from smks_core.maya.rigging.create import preset_curve
