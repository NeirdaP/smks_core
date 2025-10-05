from smks_core.api.shaders_tool._controller import ShadersToolController
from smks_core.api.shaders_tool._model import ShadersToolModel
from smks_core.api.shaders_tool.view.shaders_maya_widget import (
    ShadersMayaWidget)


class ShadersTool:
    def __init__(self):
        self._model = ShadersToolModel()
        self._view = ShadersMayaWidget()
        self._controller = ShadersToolController(self._model, self._view)

    def run(self):
        self._view.show()
