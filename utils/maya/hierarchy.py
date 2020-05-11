"""Hierarchy Tools."""
import os
import logging
import pprint
import maya.cmds
from supa.tools.lib.py_tools import supa_json
from supa.tools.lib.py_tools.pipe import tools


SPACE = ' ' * 4


class MayaItem(object):
    '''
    Create an object that gets the short name of a maya object and instantly
    gets his children hierarchy recursively
    '''
    def __init__(self, short_name, parent=None):
        super(MayaItem, self).__init__()

        self.logger = logging.getLogger('|')
        self.logger.setLevel(logging.INFO)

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
        logger = self.logger
        logger.debug(
            '{}getting children for {}...'
            .format(self.indent, self.short_name))
        self.children_short_names = maya.cmds.listRelatives(
            self.short_name, c=True, type='transform')
        logger.debug(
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
        self.matrix = maya.cmds.xform(
            self.short_name, q=True, matrix=True, ws=True)
        return self.matrix

    def update_xform_dict(self):
        self.logger.setLevel(logging.DEBUG)
        self.logger.debug(
            '{}Storing {} xform...'.format(self.indent, self.short_name))
        self.xform_dict[self.short_name] = self.get_matrix()
        if self.children:
            for child in self.children:
                child_xform = child.update_xform_dict()
                if child_xform:
                    self.logger.debug(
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
            self.logger.warning(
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

        self.logger.info('Saving xform at path {}...'.format(file_path))

        if supa_json.write_file(self.xform_dict, file_path):
            self.logger.info(
                'Successfully saved xform at: "{}"'.format(file_path))

    def apply_xform(self, xform_dict=None):
        maya.cmds.undoInfo(openChunk=True)
        self.logger.info(xform_dict)
        if not xform_dict:
            xform_dict = self.xform_dict
        # self.print_xform_dict()
        self.logger.info(
            '{}Applying matrix to "{}"...'
            .format(self.indent, self.short_name))
        matrix = xform_dict.get(self.short_name)
        self.logger.info(
            '{}{}matrix: {}...'.format(self.indent, self.space, matrix))
        if not matrix:
            self.logger.warning(
                'No matrix found for "{}"'.format(self.short_name))
            self.logger.info('self:xform_dict:')
            pprint.pprint(xform_dict)
            return
        maya.cmds.xform(self.short_name, matrix=matrix, ws=True)
        if self.children:
            for child in self.children:
                child.apply_xform(xform_dict)
        maya.cmds.undoInfo(closeChunk=True)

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
            self.logger.warning('No filepath to read dict from.')
            return
        if not os.path.exists(path):
            message = 'Directory "{}" does not exist!'.format(path)
            self.logger.error(message)
            raise RuntimeError(message)
            os.makedirs(path)

        file_path = os.path.join(path, 'face_config.json')
        self.logger.info('Reading file: "{}"...'.format(file_path))
        self.xform_dict = supa_json.get_dict_from_file(file_path)

    def print_xform_dict(self):
        self.update_xform_dict()
        if self.xform_dict:
            pprint.pprint(self.xform_dict)

    def get_xform_dict(self):
        return self.xform_dict

    def get_parent(self):
        return self.parent


def check_root_joint(joint):
    object_type = maya.cmds.objectType(joint)
    message = None
    if not object_type == 'joint':
        message = (
            "Given item '{}' ('{}') is not a joint".format(joint, object_type))
        return message
    parents = maya.cmds.listRelatives(joint, p=True, type='joint')
    if parents:
        message = (
            "Givent joint has a joint parent ('{}') and is probably not a root"
            ".".format(parents[0]))
    return message


def get_full_hierarchy(root_joint):
    """Return full hierarchy."""
    logger = logging.getLogger('get_full_hierarchy')
    logger.setLevel(logging.DEBUG)
    reversed_relatives = maya.cmds.listRelatives(root_joint, ad=True)
    relatives = list(reversed(reversed_relatives))
    relatives.insert(0, root_joint)
    logger.debug('relatives:')
    return relatives

def get_parent(item):
        """Return given item's parent in maya hierarchy."""
        relatives = maya.cmds.listRelatives(item, parent=True)
        logging.info('{}relatives: {}'.format(SPACE, relatives))
        if relatives:
            logging.info(
                '{}Found {} relative'.format(SPACE * 2, len(relatives)))
            for relative in relatives:
                logging.info('{}- {}'.format(SPACE, relative))
            return relatives[0]
        else:
            return None
