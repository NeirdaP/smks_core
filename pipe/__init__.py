# """
#  .. codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
# """
"""Pipe Lib Module."""

CLEAN_SUFFIX = 'clean_backup'
CLEAN_BACKUP_GRP = '_'.join([CLEAN_SUFFIX, 'grp'])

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
    pass


class EmptyResultSetError(Exception):
    pass


class SceneTypeError(Exception):
    pass
