"""Hierarchy Tools."""
import os
import pprint

import maya.cmds as mc
import pymel.core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.pipe import tools

from smks_core.utils.maya import pymel_tools
from smks_core.utils.python import json_tools


def get_indent(input_int):
    """
    :param input_int: positive Integer
    """
    if input_int < 0:
        raise ValueError(f'input_int should be stricly positive (got '
                         f'{input_int}).')
    return SPACE * input_int


class MayaItem(object):
    """
    Create an object that gets the short name of a maya object and instantly
    gets his children hierarchy recursively.
    """
    def __init__(self, short_name, parent=None):
        super(MayaItem, self).__init__()

        self.short_name = short_name

        self.depth = 0
        self.parent = None
        if parent:
            self.parent = parent
            self.depth = self.parent.depth + 1
        self.children_short_names = []
        self.children = []

        self.space = ' ' * 4
        self.indent = self.space * self.depth
        self.xform_dict = {}

        self.get_children()

    def get_children(self):
        self.children_short_names = mc.listRelatives(self.short_name, c=True,
                                                     type='transform')
        if self.children_short_names:
            for child_short_name in self.children_short_names:
                child = MayaItem(child_short_name, self)
                self.children.append(child)

    def print_children(self):
        if self.children:
            for child in self.children:
                child.print_children()

    def get_matrix(self):
        self.matrix = mc.xform(
            self.short_name, q=True, matrix=True, ws=True)
        return self.matrix

    def update_xform_dict(self):
        self.xform_dict[self.short_name] = self.get_matrix()
        if self.children:
            for child in self.children:
                child_xform = child.update_xform_dict()
                if child_xform:
                    self.xform_dict.update(child_xform)
        return self.xform_dict

    def get_export_path(self, path=None):
        if not path:
            root = tools.get_scene_info('root')
            project = tools.get_scene_info('project')
            asset = tools.get_scene_info('asset')
            current_user = tools.get_current_user()

            export_path = os.path.join(root, project, 'AWAY', 'Users',
                                       current_user, asset, 'face_config')
        else:
            export_path = path

        if not os.path.exists(export_path):
            os.makedirs(export_path)

        file_path = os.path.join(export_path, 'face_config.json')
        return file_path

    def export_xform(self, path=None):
        self.update_xform_dict()
        file_path = path
        if not path:
            file_path = self.get_export_path()

        if not file_path:
            raise RuntimeError('No path to write json file')

        json_tools.write_json_file(self.xform_dict, file_path)

    def apply_xform(self, xform_dict=None):
        mc.undoInfo(openChunk=True)
        if not xform_dict:
            xform_dict = self.xform_dict
        matrix = xform_dict.get(self.short_name)

        assert matrix, f'Expected a matrix, got: {matrix}.'

        mc.xform(self.short_name, matrix=matrix, ws=True)
        if self.children:
            for child in self.children:
                child.apply_xform(xform_dict)
        mc.undoInfo(closeChunk=True)

    def import_xform(self, path=None):
        if not path:
            root = tools.get_scene_info('root')
            project = tools.get_scene_info('project')
            asset = tools.get_scene_info('asset')
            current_user = tools.get_current_user()

            path = os.path.join(root, project, 'AWAY', 'Users', current_user,
                                asset, 'face_config')

        assert path, f'Expected a path, got: {path}.'
        if not os.path.exists(path):
            message = 'Directory "{}" does not exist!'.format(path)
            self.LOGGER.error(message)
            raise RuntimeError(message)
            os.makedirs(path)

        file_path = os.path.join(path, 'face_config.json')
        self.xform_dict = json_tools.get_json_content(file_path)

    def print_xform_dict(self):
        self.update_xform_dict()
        if self.xform_dict:
            pprint.pprint(self.xform_dict)

    def get_xform_dict(self):
        return self.xform_dict

    def get_parent(self):
        return self.parent


def parent(child, parent):
    """parent given child to given parent en return new child name."""
    return mc.parent(child, parent)[0]


def unparent(item):
    """Unparent item and returns his previous parent's name."""
    stored_item_parent = pm.listRelatives(item, p=True)
    pm.parent(item, world=True)
    return stored_item_parent


def check_root_joint(joint):
    object_type = mc.objectType(joint)
    message = None
    if not object_type == 'joint':
        message = (
            "Given item '{}' ('{}') is not a joint".format(joint, object_type))
        return message
    parents = mc.listRelatives(joint, p=True, type='joint')
    if parents:
        message = (
            "Givent joint has a joint parent ('{}') and is probably not a root"
            ".".format(parents[0]))
    return message


def get_full_hierarchy(root_joint):
    """Return full hierarchy."""
    reversed_relatives = mc.listRelatives(root_joint, ad=True)
    relatives = list(reversed(reversed_relatives))
    relatives.insert(0, root_joint)
    return relatives


def get_parent(item):
    """Return given item's parent in maya hierarchy."""
    relatives = mc.listRelatives(item, parent=True)
    if relatives:
        return relatives[0]
    else:
        return None


def get_root(items):
    """Find the closer from root items in given list."""
    for item in items:
        pass


def get_all_parents(item, all_parents=[]):
    """
    :param item:
    :return: a list of all parents
    :rtype' list
    """
    item = pymel_tools.get_pymel_item(item)
    indent = len(all_parents)

    parent = item.getParent()
    if parent is not None:
        all_parents.append(parent)
        get_all_parents(parent, all_parents=all_parents)

    return all_parents

def get_transforms_recursive(items, maya_type='transform'):
    assert isinstance(items, tuple), ('Expected an iterable of type tuple, '
                                      f'got: {items} of type {type(items)}.')
    for item in items:
        if pm.objExists(item) == 0:
            raise NameError(f"Item '{item}' doesn't exist.")
    items_recursive = list(items)
    items_recursive += pm.listRelatives(items_recursive, ad=True,
                                        type=maya_type)
    return items_recursive

