from enum import Enum


class FileMode(Enum):
    """
    Indicate what the dialog is to return.
    0 Any file, whether it exists or not.
    1 A single existing file.
    2 The name of a directory. Both directories and files are displayed in the
    dialog.
    3 The name of a directory. Only directories are displayed in the dialog.
    4 Then names of one or more existing files.
    """
    ANY_FILE = 0
    SINGLE_EXISTING_FILE = 1
    DIR_NAME_FILES_VISIBLE = 2
    DIR_NAME = 3
    MULTIPLE_EXISTING_FILES = 4


class MayaUIType:
    SHELF_LAYOUT = 'shelfLayout'
    TAB_LAYOUT = 'tabLayout'


class SelectType(Enum):
    ALL = -1
    NONE = 0
    HANDLE = 1
    JOINT = 2
    CURVE = "Curve"

    SURFACE = "Surface"
    NURBS_SURFACES = "nurbsSurface"
    POLY_SURFACES = "polymesh"
    # PLANES = "plane"

    DEFORMERS = 5
    DYNAMIC = 6
    RENDERING = 7
    MISCELLANEOUS = 8
