from smks_core.shared_controllers.maya_rigging_controller import (
    MayaRiggingController)
from supa.lib.py_tools.qt.maya_panels import close_node_editors_windows


class MayaUIController(MayaRiggingController):
    def __init__(self):
        super().__init__()

    @staticmethod
    def close_node_editor():
        close_node_editors_windows()
