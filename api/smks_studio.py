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

from smks_core.maya.animation import remove_all_anim_curves

from smks_core.maya.nodes.shapes.get.pymel import get_children_shapes

from smks_core.maya.nodes.create.elements import RigElements

from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.maya.naming_conventions.tools import get_convention

