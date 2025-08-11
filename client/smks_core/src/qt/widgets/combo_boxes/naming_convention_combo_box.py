# Core - Naming Conventions
from smks_core.src.maya.naming_conventions.utils import (get_convention_names,
                                                         get_conventions)

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.type_combo_box import TypeComboBox
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class NamingConventionComboBox(TypeComboBox):
    """Naming Convention"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.types = get_convention_names()
        self.conventions = get_conventions()
        self.set_items()
        self.setCurrentIndex(0)

    @staticmethod
    def get_icon(_type):
        kwargs = {'color': 'yellow'} if _type == 'supamonks' else {}
        return SmartIcon(_type, **kwargs)

    def get(self):
        index = self.currentIndex()
        return_value = self.conventions[index]
        return return_value
