
import os
import sys
from . import rotate_orders
from . import character_sets

script_path = os.path.join(
    'E:', os.path.sep, 'system', 'profiles', 'simonreynaud.SUPAMONKS',
    '_scripts', 'suparig')
network_path = os.path.join(
    'L:', os.path.sep, 'SCRIPTBANK', 'Maya', 'SetupLIB', 'Simonk')

_path = script_path if os.path.isdir(script_path) else network_path

if _path not in sys.path:
    sys.path.append(_path)


def set_rotate_orders():
    rotate_orders.set_rotate_orders()


def create_character_sets(type_suffix):
    character_sets.create_character_sets(type_suffix)
