import pprint
import maya_shader_tools

import smks_core.src.maya.core.nodes.dg.shader_utils
from . import add_minuscule_shaders
import sys

debug = 0

hook_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/hook_tools/'
supa.lib.py_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/src.lib.py_tools'

module_bank = supa.lib.py_tools_path

if module_bank not in sys.path:
    print('Updating sys.path with module_bank...')
    sys.path.append(module_bank)


    if debug:
        print('sys.path:')
        pprint.pprint(sys.path)


smks_core.src.maya.core.nodes.dg.shader_utils.remove_all_shaders()
add_minuscule_shaders.add_minuscule_shaders()
