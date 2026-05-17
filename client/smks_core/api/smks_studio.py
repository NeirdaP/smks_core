"""
Module: api.smks_studio

This module provides a collection of utility functions and tools for working
with Autodesk Maya.
It includes operations for shading, animation, cameras, bounding boxes,
attributes, and rigging.

Features:
- Shading management: Functions for assigning, retrieving, and managing shaders
and shading groups.
- Animation: Utilities for managing animation curves and removing them from
objects.
- Cameras: Tools for creating and rigging cameras in a Maya scene.
- Bounding Boxes: Functions for retrieving node dimensions.
- Attributes: Operations to manage and retrieve attribute connections.
- Rigging: Functions for rigging cameras, actors, and creating preset curves.
"""

# Core - Api
from smks_core.api._services import _exported_names

# Core - Maths
from smks_core.src.smks_utils.maths import ALL_AXES

# Core - Maya
from smks_core.src.maya.core.animation.utils import remove_all_anim_curves
from smks_core.src.maya.core.nodes.dag.bounding_boxes import get_node_dimensions

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    get_available_attr_from_multi, dependencies_of)
from smks_core.src.maya.core.nodes.cameras import create_default_camera
from smks_core.src.pymel.core.utils import (create_preset_curve,
                                            get_assigned_shaders)
from smks_core.src.pymel.core.nodes.dag.shapes.utils import get_children_shapes

# Core - Maya - Rigging
from smks_core.src.pymel.core.actor_utils import actorize
from smks_core.src.pymel.core.cam_rig_builder import rig_cams

# Core - Maya - Shaders
from smks_core.src.maya.core.nodes.dg.shader_utils import (
    get_shaders_from_objects, get_shaders_assignations,
    get_shading_engines_assignations, assign_shader,
    assign_from_baked_assignations, get_shaders_from_shading_node,
    get_shading_group_from_shader)

# __all__ is built dynamically so IDE refactors keep it in sync with imports
__all__ = _exported_names(
    remove_all_anim_curves,
    get_node_dimensions,
    get_available_attr_from_multi,
    dependencies_of,
    create_default_camera,
    create_preset_curve,
    get_children_shapes,
    assign_shader,
    actorize,
    rig_cams,
    get_assigned_shaders,
    get_shaders_from_objects,
    get_shaders_assignations,
    get_shading_engines_assignations,
    assign_from_baked_assignations,
    get_shaders_from_shading_node,
    get_shading_group_from_shader,
    ALL_AXES,
)
