# Standard libraries
import sys
import pprint

# Core - Maya
from smks_core.src.maya.core.nodes.dg.shader_utils import remove_all_shaders

# Local Imports
from .add_minuscule_shaders import add_minuscule_shaders


debug = 0

hook_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/hook_tools/'
py_tools_path = 'M:/KABARET_PROJECTS/MINUS/SYSTEM/TOOLS/SETUP/SCRIPTS/python/src.lib.py_tools'

module_bank = py_tools_path

if module_bank not in sys.path:
    print('Updating sys.path with module_bank...')
    sys.path.append(module_bank)

    if debug:
        print('sys.path:')
        pprint.pprint(sys.path)


remove_all_shaders()
add_minuscule_shaders()
