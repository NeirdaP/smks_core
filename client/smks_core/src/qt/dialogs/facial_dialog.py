from qtpy.QtWidgets import QVBoxLayout, QTabWidget

from smks_core.src.logging.singletons import LOGGER

from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.check_widget\
    import CheckWidget
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.clean_tab\
    import CleanTab
from maya_tools.supa.lib.py_tools.features.facial_panel.facial_panel_widgets.\
    facial_create_ui import FacialCreateWidget
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget


class FacialWidget(MayaWidget):
    """Facial Ui Model."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'facial_dialog'

    def __init__(self, model_instance):
        """Constructor."""

        super().__init__()

        self.model = model_instance
        self.current_tab = None

        self.setLayout(QVBoxLayout())

        tabs = QTabWidget()
        tabs.currentChanged.connect(self.current_tab_changed)
        self.layout().addWidget(tabs)

        # Create Widget ----------------------------------------------------
        tabs.addTab(FacialCreateWidget(), 'Create')
        tabs.addTab(CheckWidget(), 'Check')
        tabs.addTab(CleanTab(), 'Clean')

    # tab_changed callbacks
    def current_tab_changed(self, info):
        LOGGER.debug(f'current_tab_changed to {info}')
        self.current_tab = info
        LOGGER.debug(f'self.current_tab is now: {self.current_tab}...')
