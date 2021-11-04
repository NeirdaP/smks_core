"""Hierarchy Tools."""
import os
from smks_core.utils.python import logging_tools
import pprint
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import pymel_tools
from smks_core.utils.python import json_tools
from smks_core.pipe import tools


SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def get_indent(input_int):
    """
    :param input_int: positive Integer
    """
    if input_int < 0:
        raise ValueError(
            'input_int should be stricly positive (got {}).'.format(input_int))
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
        LOGGER.debug(
            '{}getting children for {}...'
            .format(self.indent, self.short_name))
        self.children_short_names = mc.listRelatives(
            self.short_name, c=True, type='transform')
        LOGGER.debug(
            '{}self.children_short_names: {}'
            .format(self.indent, self.children_short_names))
        if self.children_short_names:
            for child_short_name in self.children_short_names:
                child = MayaItem(child_short_name, self)
                self.children.append(child)

    def print_children(self):
        if self.children:
            print('{}{}'.format(self.indent, self.short_name))
            for child in self.children:
                child.print_children()

    def get_matrix(self):
        self.matrix = mc.xform(
            self.short_name, q=True, matrix=True, ws=True)
        return self.matrix

    def update_xform_dict(self):
        self.LOGGER.debug(
            '{}Storing {} xform...'.format(self.indent, self.short_name))
        self.xform_dict[self.short_name] = self.get_matrix()
        if self.children:
            for child in self.children:
                child_xform = child.update_xform_dict()
                if child_xform:
                    self.LOGGER.debug(
                        '{}{}Updating xform_dict with {}...'
                        .format(self.indent, self.space, child.short_name))
                    self.xform_dict.update(child_xform)
        return self.xform_dict

    def get_export_path(self, path=None):
        if not path:
            root = tools.get_scene_info('root')
            project = tools.get_scene_info('project')
            asset = tools.get_scene_info('asset')
            current_user = tools.get_current_user()

            export_path = os.path.join(
                root, project, 'AWAY', 'Users', current_user, asset,
                'face_config')

        else:
            export_path = path

        if not os.path.exists(export_path):
            self.LOGGER.warning(
                'Directory "{}" does not exist! Creating it...'
                .format(export_path))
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

        self.LOGGER.debug('Saving xform at path {}...'.format(file_path))

        if json_tools.write_file(self.xform_dict, file_path):
            self.LOGGER.debug(
                'Successfully saved xform at: "{}"'.format(file_path))

    def apply_xform(self, xform_dict=None):
        mc.undoInfo(openChunk=True)
        self.LOGGER.debug(xform_dict)
        if not xform_dict:
            xform_dict = self.xform_dict
        # self.print_xform_dict()
        self.LOGGER.debug(
            '{}Applying matrix to "{}"...'
            .format(self.indent, self.short_name))
        matrix = xform_dict.get(self.short_name)
        self.LOGGER.debug(
            '{}{}matrix: {}...'.format(self.indent, self.space, matrix))
        if not matrix:
            self.LOGGER.warning(
                'No matrix found for "{}"'.format(self.short_name))
            self.LOGGER.debug('self:xform_dict:')
            pprint.pprint(xform_dict)
            return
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

            path = os.path.join(
                root, project, 'AWAY', 'Users', current_user, asset,
                'face_config')

        if not path:
            self.LOGGER.warning('No filepath to read dict from.')
            return
        if not os.path.exists(path):
            message = 'Directory "{}" does not exist!'.format(path)
            self.LOGGER.error(message)
            raise RuntimeError(message)
            os.makedirs(path)

        file_path = os.path.join(path, 'face_config.json')
        self.LOGGER.debug('Reading file: "{}"...'.format(file_path))
        self.xform_dict = json_tools.get_dict_from_file(file_path)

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
    LOGGER.debug('Unparenting item from its parent...')
    stored_item_parent = pm.listRelatives(item, p=True)
    LOGGER.debug('{}stored_item_parent: {}'.format(SPACE, stored_item_parent))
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
    LOGGER.debug('relatives:')
    return relatives


def get_parent(item):
    """Return given item's parent in maya hierarchy."""
    relatives = mc.listRelatives(item, parent=True)
    LOGGER.debug('{}relatives: {}'.format(SPACE, relatives))
    if relatives:
        LOGGER.debug(
            '{}Found {} relative'.format(SPACE * 2, len(relatives)))
        for relative in relatives:
            LOGGER.debug('{}- {}'.format(SPACE, relative))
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
    LOGGER.debug('{}- {}'.format(get_indent(indent), item))
    LOGGER.debug('{}all_parents ({}): {}'.format(
        get_indent(indent + 1), len(all_parents), all_parents))

    parent = item.getParent()
    LOGGER.debug('{}parent: {}'.format(get_indent(indent + 1), parent))
    if parent is not None:
        all_parents.append(parent)
        get_all_parents(parent, all_parents=all_parents)

    LOGGER.debug(
        '{} Item has no parent ({}). Returning all parents.'
        .format(SPACE * (len(all_parents) + 2), parent))
    LOGGER.debug('{}all_parents ({}): {}'.format(
        get_indent(indent + 1), len(all_parents), all_parents))

    return all_parents
