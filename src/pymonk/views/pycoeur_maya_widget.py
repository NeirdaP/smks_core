from smks_core.src.pymonk.views.blocks.body.picker_body_widget import (
    PycoeurBodyWidget)
from smks_core.src.pymonk.views.blocks.headers.pycoeur_header import (
    PycoeurHeader)


from smks_core.src.pymonk.views.blocks.footers.pycoeur_footer_widget import (
    PycoeurFooterWidget)
from smks_core.src.pymonk.views.widgets.pymonk_base_main_maya_widget import (
    PymonkBaseMayaWidget)
from smks_core.src.qt.widgets.graphics_views.smart_graphics_view import (
    SmartGraphicsView)


class PycoeurMayaWidget(PymonkBaseMayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'pycoeur_view'
    icon_name = 'pycoeur'

    def __init__(self):
        super().__init__()
        # self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        scene = SmartGraphicsView()
        self.asset_edit_widget = PycoeurBodyWidget(scene)

        self.footer_widget = PycoeurFooterWidget()

        self.layout().addWidget(self.header)
        self.layout().addWidget(self.asset_edit_widget)
        self.layout().addWidget(self.footer_widget)

    def set_edges_display(self, state):
        self.current_graph.set_edges_display(state)

    def set_controller(self, controller):
        super().set_controller(controller)
        self.header.set_controller(controller)
        self.footer_widget.set_controller(controller)
