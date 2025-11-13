from typing import List

from pymel.core.nodetypes import Shape

from smks_core.api.shaders_tool._model import ShadersToolModel
from smks_core.api.shaders_tool.view.shaders_maya_widget import (
    ShadersMayaWidget)
from smks_core.src.pymel.core.nodes.dag.shapes.utils import get_ghost_shapes
from smks_core.src.pymel.core.utils import get_assigned_shaders


class ShadersToolController:

    def __init__(self, model: ShadersToolModel, view: ShadersMayaWidget):
        self._model = model
        self._view = view

        self._signals_to_slots = {
            view.geometries_changed: self._updates_lists,
            view.unassign_shader_clicked: self._unassign_shader,
            view.delete_ghost_shape_clicked: self._delete_ghost_shape,
            view.assign_shader_clicked: self._assign_shader,
            view.restore_shaders_clicked: self._restore_shaders,
        }
        connect_signals_to_slots(self._signals_to_slots)

    @property
    def model(self) -> ShadersToolModel:
        return self._model

    @property
    def view(self) -> ShadersMayaWidget:
        return self._view

    @property
    def selected_shaded_geometry(self):
        return self.model.selected_shaded_geometry

    @property
    def selected_shape(self):
        return self.selection_shapes[self.shapes_list_wid.currentRow()]

    @property
    def selected_shader(self):
        return self.shaders[self.shaders_list_wid.currentRow()]

    @property
    def selection_shapes(self) -> List[Shape]:
        return self.selected_shaded_geometry.getShapes()

    @property
    def ghost_shapes(self):
        return get_ghost_shapes(self.selected_shaded_geometry)

    def _updates_lists(self):
        self.view.clear()
        self.model.clear_shaders()
        self.shader_items = []
        self.shape_items = []
        self.shaded_shapes = []
        face_assignation = False
        if self.selection_shapes:
            for shape in self.selection_shapes:
                shape_item = self.view.add_shape_item(str(shape))
                shape_item.assigned_shaders = get_assigned_shaders(shape)

                self.shape_items.append(shape_item)

                if shape_item.assigned_shaders:
                    if len(shape_item.assigned_shaders) > 1:
                        face_assignation = True
                    for assigned_shader in shape_item.assigned_shaders:
                        if assigned_shader not in self.shaders:
                            self.shaders.append(assigned_shader)
                            self.shaded_shapes.append([])
                            self.shaded_shapes[-1].append(shape)

        if self.shaders:
            for shader, shaded_shapes in zip(self.shaders, self.shaded_shapes):
                shader_item = self.view.add_shader_item(shader)
                shader_item.shaded_shapes = shaded_shapes
                self.shader_items.append(shader_item)
            message = ''
            if len(self.shaders) > 1:
                message += (
                    'More than one shader has been found on various shapes of '
                    'the same item.\nPlease make sure that only the correct '
                    'shader is assigned'.format(self.selected_shaded_geometry))

            if face_assignation:
                face_assignation_message = (
                    'More than one shader has been found connected to a single'
                    ' shape while face shading assignation is forbidden.\n'
                    'Please refer to your lead.')
                if message:
                    message += face_assignation_message
                else:
                    message = face_assignation_message

            self.view.update_diagnosis(message)

    @show_error_dialog
    def _assign_shader(self):
        dialog = Dialog(shaders=self.shaders,
                        message='please select shader to assign')
        shader_index = dialog.exec_()
        shader_to_assign = None
        if shader_index < 0:
            # display.message('Aborted by user')
            raise RuntimeError('Aborted by user')
        try:
            shader_to_assign = str(self.shaders[shader_index])
            assign_shader_to_items([self.selected_shape],
                                   shader=self.shaders[shader_index])

        except ReferencedShadingError as e:
            dialog = RoundedConfirmDialog(
                    message=f'Selected geometry "{e.shape}" is assigned to a shader'
                            f', which does not longer exist, from a previous '
                            f'version of the reference "{e.reference}".\nThis '
                            f'reference needs to be unloaded in order to '
                            f'automatically remove the irrelevant referenceEdits.'
                            f'\nThis action is not undoable.\nDo you want to '
                            f'continue ?')
            if dialog.exec_():
                remove_reference_shader_edits(e.reference, e.shape)
                assign_shader_to_items([self.selected_shape, ],
                                       shader_to_assign)

    @show_error_dialog
    def _unassign_shader(self):
        dialog = RoundedConfirmDialog(
                message='Are you sure you want to unassign shader from shape '
                        f'{self.selected_shape}?')
        if not dialog.exec_():
            raise RuntimeError('Aborted by user')
        unassign_shader(self.selected_shape)

    @show_error_dialog
    def _delete_ghost_shape(self):
        """Delete selected shape (only if it's a real ghost shape)"""
        dialog = RoundedConfirmDialog(message=f'Are you sure you want '
                                              f'to delete shape '
                                              f'{self.selected_shape} ?')
        if not dialog.exec_():
            raise RuntimeError('Aborted by user')

        if not self.shapes_list_wid.currentItem().intermediate:
            raise RuntimeError(f'Selected shape {self.selected_shape} is not '
                               f'an intermediate shape hence cannot be a '
                               f'ghost shape.\nDelete aborted.')
        if not self.shapes_list_wid.currentItem().ghost:
            raise RuntimeError(f'Selected shape {self.selected_shape} is not '
                               f'identified as a ghost shape.\nDelete aborted.')  # else:  #     raise RuntimeError(  #         'Selected shape {} has connections and is not a ghost shape.'  #         '\nDelete aborted.'  #         .format(self.selected_shape))

    @show_error_dialog
    def _restore_shaders(self):
        raise RuntimeError('Not implemented yet.')
