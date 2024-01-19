# """
#  .. codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
# """
"""Pipe Lib Module."""

import os
import tempfile

# Paths
# USER_DIRECTORY = os.path.expanduser("~")
# C:/system/profiles/simonk/Documents

USER_DIRECTORY = tempfile.gettempdir()
# C:\system\profiles\simonk\AppData\Local\Temp
OBJ_EXPORT_PATH = os.path.join(USER_DIRECTORY, 'obj_export')

# Length Puppet
LENGTH_PUPPET_NAMESPACE = 'length_puppet'
LENGTH_PUPPET_REF_NODE = f'{LENGTH_PUPPET_NAMESPACE}RN'
LENGTH_PUPPET_FILE_NAME = f'{LENGTH_PUPPET_NAMESPACE}.ma'
LENGTH_PUPPET_FILE_PATH = os.path.join('L:',
                                       os.path.sep,
                                       'RIGBANK',
                                       LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_FILE_NAME)


CLEAN_SUFFIX = 'clean_backup'
CLEAN_BACKUP_GRP = '_'.join([CLEAN_SUFFIX, 'grp'])

# Rigging
SKIN_DATA_FOLDER_NAME = 'skin'
GUIDES_DATA_FOLDER_NAME = 'guides'
SHAPES_DATA_FOLDER_NAME = 'shapes'
ASSET_STRUCTURE_DATA_FOLDER_NAME = 'asset_structure'

# DEFALT_VERSION = 'valid'
# DEFAULT_SCENE_TYPE = 'skin'

# Lighting settings
MSH_GRP = 'msh_grp'
VRAY_ATTR = 'vrayUserAttributes'  # OBSOLETE

# Facial -> Setup settings
RESULTS_SET_NAME = 'results_set'
RESULT_PART = 'RESULT'
HIDE_SET_NAME = 'hide_set'
HEAD_CHILDREN_SET_NAME = 'head_children_set'

# per project settings
project_settings = {'minus': {'NS': ('CHARS', 'PROPS', 'CAM'), }, }

ASSET_TYPES = ('CHARS', 'PROPS', 'CAMS', 'SETS')

# Namespace settings
FACIAL_NS = 'facial'
MINUS_NS = project_settings.get('minus').get('NS')

# Golaem attributes
GLM_SUFFIX = 'glm'
SKIN_DATA_EXT = 'json'
GUIDES_DATA_EXT = 'json'
SHAPES_DATA_EXT = 'json'
ASSET_STRUCTURE_DATA_EXT = 'json'


def find_attr_in_parents(start_object, attribute_name):
    """
    Check all parents to find an attribute corresponding to attribute_name
    Only designed for Organ Flow
    :param start_object: object from which we check parents
    :param attribute_name: the name of attribute to find
    :return: the corresponding attribute if it exists, None otherwise
    """
    parent = start_object._mng.parent
    while parent:
        try:
            return getattr(parent, attribute_name)
        except AttributeError:
            parent = parent._mng.parent
    return None


class NoResultSetError(Exception):
    def __init__(self, message):
        super(NoResultSetError, self).__init__(message)


class EmptyResultSetError(Exception):
    def __init__(self, message):
        super(EmptyResultSetError, self).__init__(message)


class SceneTypeError(Exception):
    def __init__(self, message):
        super(SceneTypeError, self).__init__(message)
