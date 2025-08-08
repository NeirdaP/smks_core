from getpass import getuser
import maya.cmds

from smks_core.src.maya.animation import remove_anim_curves
from smks_core.src.maya.pattern_actions import (delete_object_from_pattern,
                                                lock_object_from_pattern)
from smks_core.src.maya.rigging.reset_attributes import store_default_values
from smks_core.src.maya.nodes.dag.shapes.tools import optimize_smooth
from maya_tools.supa.lib.py_tools._archive.get_set_members import get_set_members
from maya_tools.supa.lib.py_tools._archive.lock_connected_anim_attr import (
    lock_connected_anim_attr)
from maya_tools.supa.lib.py_tools._archive.update_anim_set import update_anim_set
from maya_tools.supa.lib.py_tools.projects.minuscule2.compute_global_scale import (
    compute_global_scale)
from maya_tools.supa.lib.py_tools.projects.minuscule2.connect_mod_vis import (
    connect_mod_vis)
from maya_tools.supa.lib.py_tools.projects.minuscule2.get_shapes_from_asset_loc import (
    get_shapes_from_asset_loc)
from maya_tools.supa.lib.py_tools.projects.minuscule2.pos_loc_test import pos_loc_test
from maya_tools.supa.lib.py_tools.projects.minuscule2.test_module import test_module

current_user = getuser()
current_project = get_scene_info('project')
current_asset = get_scene_info('asset')

debug = 1
# supa.lib.py_tools_path = os.path.join(
#     'M:', os.path.sep, 'KABARET_PROJECTS', 'MINUS', 'SYSTEM', 'TOOLS',
#     'SETUP', 'SCRIPTS', 'python'
# )

# additionnal_paths = [supa.lib.py_tools_path]
# for path in additionnal_paths:
#     if path not in sys.path:
#         print "Updating sys.path with '%s'..." % path
#         sys.path.append(path)
#         if debug:
#             for sys_path in sys.path:
#                 print sys_path

# Connect mod_vis
try:    # replace by   if asset == cox...
    connect_mod_vis()
except Exception:
    pass

# Clean animation controllers -------------------------------------------------
# Update anim_set since only its content will be cleaned from Anim Curves
controllers_set = update_anim_set()

# Remove Anim Curves (only on anim_set's members)
remove_anim_curves()

# Get animation controllers from controllers_set
anim_controllers = get_set_members(selection_set=controllers_set)

if anim_controllers:
    # store default value for global reset attributes
    store_default_values(anim_controllers=anim_controllers)

# User Specifics---------------------------------------------------------------
if current_user == 'simonreynaud':
    test_module()   # test_module

if current_user == 'cgirard':
    delete_object_from_pattern(sfx='_skin_proxy')
    lock_connected_anim_attr()

# Lock sensitive items --------------------------------------------------------
# Lock every item named '*_null'
lock_object_from_pattern('*_null')

# Lock every item named '*_parent'
lock_object_from_pattern('*_parent')

# Lock every item named '*_grp'
lock_object_from_pattern('*_grp')

# Project Specifics -----------------------------------------------------------
bksn = maya.cmds.ls('_'.join((current_asset, 'BKSN')), sn=True)
if bksn:
    shapes = maya.cmds.sets('Lana_BKSN', q=True)
if current_project == 'minus':
    # Compute Global Scale
    compute_global_scale()

    # Test if POS_xxx_LOC exists
    pos_loc_test()

    # Get Shapes from asset_loc
    shapes = get_shapes_from_asset_loc()
else:
    shapes = []

if shapes:
    # Optimize Shapes' smooth
    optimize_smooth(items=shapes)
