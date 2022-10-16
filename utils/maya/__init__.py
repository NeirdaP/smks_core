import maya.cmds as cmds
from .attributes import JOINT_DISPLAY_NONE
from .attributes import MULTI_ATTRIBUTE_TYPES
from .attributes import MULTI_TO_SIMPLE_TYPES
from .attributes import XFORM_ATTRIBUTES
from .attributes import DISPLAY_TYPES
from .attributes import XFORM_ATTS_EXTENDED
from .attributes import JOINTS_XFORM_ATTS_EXTENDED
from .axes import AXES
from .axes import NEG_AXES
from .axes import ALL_AXES
from .axes import AXES_VEC
from .axes import ALL_AXES_VEC
from .axes import NEG_AXES_VEC
from .axes import MIRROR_PLANES
from .blendshapes import BLENDSHAPE_TYPES, PM_BLENDSHAPE_TYPES
from .display import MAYA_COLORS
from .shapes import COMPONENT_NAMES
from .shapes import PM_COMPONENT_TYPES
from .shapes import DEFAULT_MAYA_SHAPE_SUFFIX
from .xforms import DEFAULT_SCALE
from .xforms import IDENTITY
from .xforms import ROTATE_ORDERS
from .xforms import TRANSFORM_TYPES, PM_TRANSFORM_TYPES
from .pymel_tools import PYMEL_TYPE_DICT
from .shapes import SHAPE_TYPES


# ATTRIBUTES AND AXES


def dependencies_of(objects, level=-1):
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=False, s=True)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
            current_level -= 1
    return dependencies


def dependent_of(objects, level=-1):
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=True, s=False)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
            current_level -= 1
    return dependencies


# Replaced it with smks_core.utils.maya.pymel_tools.get_pymel_item() function
# def cmds_compatibility(func):
#     """
#     This decorator make your function compatible with maya.cmds
#     It converts str parameters into PyNode
#     beware to kwargs which are not yet converted to PyNode
#     beware if you have str parameters you don't want to convert
#     """
#     @wraps(func)
#     def new_func(*args, **kwargs):
#         new_args = []
#         has_str = False
#         print(args)
#         for arg in args:
#             if isinstance(arg, basestring):
#                 new_args.append(pm.PyNode(arg))
#                 has_str = True
#             elif isinstance(arg, (list, tuple)):
#                 has_str = any(isinstance(a, basestring) for a in arg)
#                 new_args.append([
#                     pm.PyNode(a) if isinstance(a, basestring) else a
#                     for a in arg])
#             else:
#                 new_args.append(arg)

#         print(new_args)
#         if has_str:
#             result = func(*new_args, **kwargs)
#             if isinstance(result, pm.PyNode):
#                 return str(result)
#             elif isinstance(result, list):
#                 return [
#                     str(child) if isinstance(child, pm.PyNode) else child
#                     for child in result]
#         return func(*new_args, **kwargs)
#     return new_func
