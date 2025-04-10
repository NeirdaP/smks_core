from typing import Optional

from pymel.core.nodetypes import Mesh

from smks_core.src.logging import LOGGER

from smks_core.src.maya.nodes.dag.shapes.uvs import get_valid_source_shape
from smks_core.src.maya.nodes.dag.shapes.uvs import get_valid_dest_shape
from smks_core.src.exceptions import TooManyShapesError, NoShapeError

from smks_core.src.pymonk.views.dialogs.name_input_dialog import (
    NameInputDialog)

from smks_core.src.qt.dialogs.choice_dialog import ChoiceDialog


class DialogFactory:
    """
    Holds every attribute, method and property relative to the Pymonk view
    """

    COLOR_DICT = {'orange': (230, 100, 0),
                  'green': (0, 230, 100),
                  'blue': (0, 100, 230)}

    def __init__(self, view):
        super().__init__(view)
        self._view = view
        self._choice_dialog = None

    def get_asset_name(self, asset: str=Optional[str]) -> str:
        """
        Run an InputDialog to ask the User to type a name
        Args:
            asset: asset_name

        Returns:
            char name
        """
        name_dialog = NameInputDialog(name=asset, parent=self._view)
        if name_dialog.exec_():
            asset_name = name_dialog.textValue()
            return asset_name
        else:
            raise NameError('Unable to get character name.')

    def get_limb_label_from_user(self, prefilled: str=None) -> str:
        """
        Run an InputDialog to ask the User to type a custom limb label
        Args:
            prefilled: optional prefilled type name

        Returns:
            User defined label str.
        """
        if prefilled is None:
            prefilled = ''
        name_dialog = NameInputDialog(name=prefilled, parent=self._view)
        if name_dialog.exec_():
            custom_limb_type = name_dialog.textValue()
            return custom_limb_type
        else:
            raise NameError('Unable to get custom limb type.')

    def get_limb_loc_from_node(self, node):
        return self._model.graph.get_limb_model_from_node(node)

    # Eye methods
    def get_source_shape(self, source_msh) -> Mesh:
        """
        Args:
            source_msh:

        Returns:
            source shape for UV transfer
        """
        try:
            source_shape = get_valid_source_shape(source_msh)
        except TooManyShapesError as e:
            self._choice_dialog = ChoiceDialog(message=str(e), items=e.shapes)
            if self._choice_dialog.exec_():
                source_shape = self._choice_dialog.user_choice
                LOGGER.info(f'source_shape: {source_shape}')
            raise NoShapeError('Unable to define source shape.')

        LOGGER.info(f'Returning source_shape: {source_shape} '
                    f'({type(source_shape)})')
        if not source_shape:
            raise RuntimeError(f'Unable to get any source_shape from '
                               f'source_msh {source_msh}')
        return source_shape

    def get_destination_shapes(self, dest_meshes):
        destination_shapes = []
        for dest_msh in dest_meshes:
            try:
                destination_shape = get_valid_dest_shape(dest_msh)
                destination_shapes.append(destination_shape)
            except TooManyShapesError as e:
                self._choice_dialog = ChoiceDialog(message=str(e),
                                                   items=e.shapes)
                if self._choice_dialog.exec_():
                    destination_shape = self._choice_dialog.user_choice
                    LOGGER.info(f'destination_shape: {destination_shape}')
                    destination_shapes.append(destination_shape)

        LOGGER.info(f'Returning destination_shapes: {destination_shapes} '
                    f'({type(destination_shapes)}')
        if not destination_shapes:
            raise RuntimeError('Unable to get any destination_shape from '
                               f'dest_meshes {dest_meshes}')
        return destination_shapes
