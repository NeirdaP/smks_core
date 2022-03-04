
import os
import sys
from . import rotate_orders
from . import character_sets
from . import pickers
from . import patch

# script_path = os.path.join(
#     'E:', os.path.sep, 'system', 'profiles', 'simonreynaud.SUPAMONKS',
#     '_scripts', 'suparig')
# network_path = os.path.join(
#     'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk')

# _path = script_path if os.path.isdir(script_path) else network_path

# if _path not in sys.path:
#     sys.path.append(_path)


def set_rotate_orders():
    rotate_orders.set_rotate_orders()

def blend_rotate_orders():
    rotate_orders.blend_rotate_orders()

def create_character_sets(type_suffix):
    character_sets.create_character_sets(type_suffix)

def import_body_picker():
    return pickers.import_body_picker()

def import_facial_picker():
    return pickers.import_facial_picker()

def shoulder_twist_patch():
    for side in ('lr'):
        patch.shoulder(side)
