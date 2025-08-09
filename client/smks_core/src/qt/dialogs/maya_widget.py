# Shiboken
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance

# Maya
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

# Core - Qt
from smks_core.src.qt.widgets.smart_widget import SmartWidget
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MayaWidget(MayaQWidgetDockableMixin, SmartWidget):
    """
    Dockable UI class designed for Autodesk Maya.

    This class inherits from MayaQWidgetDockableMixin and QDialog, providing a
    base for creating dockable dialogs within the Maya environment.

    Attributes:
        ui_name (str): The unique name used to identify and distinguish the
        dialog.
        icon_name (str): The name of the icon for the dialog. If provided,
            it is set as the window icon using SmartIcon.
    """
    ui_name = 'maya_dialog'
    icon_name = None

    def __init__(self):
        super().__init__()

        # Setup window's properties
        self.setWindowTitle(self.ui_name)
        if self.icon_name:
            self.setWindowIcon(SmartIcon(self.icon_name))
        self.resize(10, 10)

    def show(self, *args, **kwargs):
        if 'dockable' in kwargs and kwargs.get('dockable') is not True:
            raise ValueError('For non dockable Dialogs, please don\'t provide '
                             'any argument to the show method as '
                             'dockable=False is not supported by the '
                             'MayaQWidgetDockableMixin.')
        super().show(*args, **kwargs)
        if self.icon_name:
            self.setWindowIcon(SmartIcon(self.icon_name))
