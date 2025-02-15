from pathlib import Path
from typing import List

from maya import cmds
import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER

from smks_core.maya.animation import get_selected_time_range

from smks_core.maya.display import display_hud_message, focus
from smks_core.maya.selection.api import selection_to_vertex_names
from smks_core.maya.ui.dialogs import file_dialog

from smks_core.exceptions import SelectionError, NoSelectedDeformableError

from smks_core.maya.selection.pymel import (get_selected_attributes,
                                            get_selected_items_of_type,
                                            get_selected_joints,
                                            get_selected_edges,
                                            get_selected_deformables,
                                            get_selected_components,
                                            get_selected_sets,
                                            get_selected_meshes,
                                            get_selected_curves,
                                            get_selected_non_linears,
                                            get_selected_non_linear_handles,
                                            get_selected_deformers,
                                            get_selected_items_of_shape_type,
                                            get_selected_transforms,
                                            select_items)
from smks_core.maya.selection.pymel import get_selected_items
from smks_core.maya.selection.cmds import track_select_order
from smks_core.python.lists import print_list


class _HandlerController(object):
    def __init__(self):
        super().__init__()
        self.handlers = set()

    def add_handler(self, handler):
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler: The handler to be added to the list.
        """
        self.handlers.add(handler)
        # for child in self.children:
        #     child.add_handler(handler)

    def remove_handler(self, handler):
        self.handlers.remove(handler)

    def add_handlers(self, handlers):
        self.handlers.update(handlers)

    def run_progress_handlers(self):
        """
        Run every declared handler method (without any argument passed.)
        This is used to notify progress of a given task.
        """
        for handler in self.handlers:
            handler()


class MayaSceneController(_HandlerController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    @staticmethod
    def view_fit(items):
        focus(items)

    def __init__(self):
        super().__init__()
        self.ordered = False

    @property
    def scene_joints(self):
        return pm.ls(type='joint')

    @property
    def selected_items(self):
        selected_items = get_selected_items()
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def selected_item(self):
        selected_items = self.selected_items
        items_amount = len(selected_items)
        if items_amount > 1:
            raise SelectionError(f'Expected only one item selected, got '
                                 f'{items_amount}')
        return selected_items[0]

    @property
    def ordered_selected_items(self):
        selected_items = get_selected_items(os=True, fl=True)
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def selected_transforms(self):
        """
        Returns:

        Raises:
            SelectionError: if
        """
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please select at least one transform node.')
        return selected_transforms

    @property
    def selected_deformables(self) -> List[Transform]:
        return get_selected_deformables(ordered_selection=self.ordered)

    @property
    def selected_controllers(self):
        """
        Return every transform from the selected_transforms that has:
            - at least one nurbsCurve shape.
            - a name that ends with '_anim'.
        :return:
        """
        selected_controllers = []
        for transform in self.selected_transforms:
            shapes = transform.getShapes()
            valid_shapes = [shape for shape in shapes if isinstance(
                shape, pm.nt.NurbsCurve)]
            if all([transform.name().endswith('_anim'), valid_shapes]):
                selected_controllers.append(transform)
        if not selected_controllers:
            raise SelectionError('Please select at least one controller '
                                 'transform.')
        return selected_controllers

    @property
    def selected_cameras(self):
        return get_selected_items_of_type('camera')

    @property
    def selected_joints(self):
        selected_joints = get_selected_joints()
        if not selected_joints:
            raise SelectionError('Please select at least one joint node.')
        return selected_joints

    @property
    def selected_curves(self):
        return get_selected_curves()

    @property
    def selected_ffd(self):
        # selected_ffd = selection.get_selected_items_of_type('lattice')
        selected_ffd = get_selected_items_of_shape_type('lattice')
        if selected_ffd:
            if len(selected_ffd) > 1:
                self.display_hud_message('Using only the last selected ffd')
            return selected_ffd[-1]
        else:
            raise RuntimeError('Please select a ffd first.')



    @property
    def selected_deformable(self) -> Transform:
        try:
            return self.selected_deformables[0]
        except IndexError as e:
            raise NoSelectedDeformableError('Expected deformable item got: '
                                            f'{self.selected_items}.')

    @property
    def selected_deformable_components(self):
        vertices = selection_to_vertex_names()
        # print_list(vertices, 'vertices')
        return pm.ls(vertices)

    @staticmethod
    def select_items(items):
        select_items(items)

    @staticmethod
    def clear_selection():
        cmds.select(cl=True)

    @staticmethod
    def get_user_file_path(load: bool=False,
                           starting_directory: str=None) -> Path:
        """
        Open a maya file dialog to get a file path from user.
        Args:
            load: True for load/open mode, False for write/save mode.
            starting_directory: starting directory when opening dialog.

        Returns:
            Single file path
        """
        file_path = file_dialog(load=load,
                                starting_directory=starting_directory)[0]
        return Path(file_path)

    def track_select_order(self):
        track_select_order()
        self.ordered = True

    @staticmethod
    def display_hud_message(message):
        """
        Display given message in the Maya viewport
        :param message:
        :type message:
        """
        LOGGER.info(message)
        print(message)
        display_hud_message(message)

    @staticmethod
    def get_item_of_type(item_type):
        LOGGER.info(f'Getting items of type: {item_type}')
        callback_dict = {
            'deformer': get_selected_deformers,
            'transform': get_selected_transforms,
            'objectSet': get_selected_sets,
            'mesh': get_selected_meshes,
            'nonLinear': get_selected_non_linears,
            'non_linear_handles': get_selected_non_linear_handles,
            'deformable': get_selected_deformables,
            'attribute': get_selected_attributes,
            'edge': get_selected_edges,
            'frame': get_selected_time_range,
            'component': get_selected_components}
        callback = callback_dict.get(item_type, get_selected_items)
        return callback()

    @staticmethod
    def uv_editor():
        cmds.TextureViewWindow()

    @staticmethod
    def file_dialog(starting_directory, file_filter, file_mode):
        return cmds.fileDialog2(startingDirectory=starting_directory,
                                fileFilter=file_filter, fileMode=file_mode)