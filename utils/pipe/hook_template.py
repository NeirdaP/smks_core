# import os
# import sys
import getpass
import maya.cmds
from smks_core.utils.maya import shapes as supa_shapes
from supa.tools.lib.py_tools import lock_object_from_pattern
from supa.tools.lib.py_tools.minuscule2 import connect_mod_vis
from supa.tools.lib.py_tools.minuscule2 import update_anim_set
from supa.tools.lib.py_tools.minuscule2 import compute_global_scale
from supa.tools.lib.py_tools import pos_loc_test
from supa.tools.lib.py_tools import get_shapes_from_asset_loc
from supa.tools.lib.py_tools import get_set_members
from supa.tools.lib.py_tools import attributes_lib
from supa.tools.lib.py_tools import test_module
from supa.tools.lib.py_tools import delete_object_from_pattern
from supa.tools.lib.py_tools import lock_connected_anim_attr
from smks_core.utils.maya import animation
from smks_core.utils.pipe import tools


current_user = getpass.getuser()
current_project = tools.get_scene_info('project')
current_asset = tools.get_scene_info('asset')

debug = 1
# supa.tools.lib.py_tools_path = os.path.join(
#     'M:', os.path.sep, 'KABARET_PROJECTS', 'MINUS', 'SYSTEM', 'TOOLS',
#     'SETUP', 'SCRIPTS', 'python'
# )

# additionnal_paths = [supa.tools.lib.py_tools_path]
# for path in additionnal_paths:
#     if path not in sys.path:
#         print "Updating sys.path with '%s'..." % path
#         sys.path.append(path)
#         if debug:
#             for sys_path in sys.path:
#                 print sys_path

# Connect mod_vis
try:    # replace by   if asset == cox...
    connect_mod_vis.connect_mod_vis()
except Exception:
    pass

# Clean animation controllers -------------------------------------------------
# Update anim_set since only its content will be cleaned from Anim Curves
controllers_set = update_anim_set.update_anim_set()

# Remove Anim Curves (only on anim_set's members)
animation.remove_anim_curves()

# Get animation controllers from controllers_set
anim_controllers = get_set_members.get_set_members(
    selection_set=controllers_set
)

if anim_controllers:
    # store default value for global reset attributes
    attributes_lib.store_default_values(anim_controllers=anim_controllers)

# User Specifics---------------------------------------------------------------
if current_user == 'simonreynaud':
    test_module.test_module()   # test_module

if current_user == 'cgirard':
    delete_object_from_pattern.delete_object_from_pattern(
        sfx='_skin_proxy'
    )
    lock_connected_anim_attr.lock_connected_anim_attr()

# Lock sensitive items --------------------------------------------------------
# Lock every item named '*_null'
lock_object_from_pattern.lock_object_from_pattern('*_null')

# Lock every item named '*_parent'
lock_object_from_pattern.lock_object_from_pattern('*_parent')

# Lock every item named '*_grp'
lock_object_from_pattern.lock_object_from_pattern('*_grp')

# Project Specifics -----------------------------------------------------------
bksn = maya.cmds.ls('_'.join((current_asset, 'BKSN')), sn=True)
if bksn:
    shapes = maya.cmds.sets('Lana_BKSN', q=True)
if current_project == 'minus':
    # Compute Global Scale
    compute_global_scale.compute_global_scale()

    # Test if POS_xxx_LOC exists
    pos_loc_test.pos_loc_test()

    # Get Shapes from asset_loc
    shapes = get_shapes_from_asset_loc.get_shapes_from_asset_loc()
else:
    shapes = []

if shapes:
    # Optimize Shapes' smooth
    supa_shapes.optimize_smooth(items=shapes)
