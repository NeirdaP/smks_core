from PySide2.QtCore import Signal
from PySide2.QtWidgets import QGridLayout

from smks_core.src.pymonk.views.blocks.headers._base_header import \
    _BaseHeader
from smks_core.src.qt.widgets.buttons.round_buttons import (GreenButton, RedButton,
                                                            YellowButton)


class PymonkHeader(_BaseHeader):
    """
    Pymonk asset layout.

    This class inherits from `_AbstractAssetLayout` and provides a layout for
    displaying and interacting with Pymonk assets.

    **Attributes:**

    * `create_asset_btn` ([`GreenButton`]): The button that creates a new asset.
    * `rename_char_btn` ([`YellowButton`]): The button that renames an asset.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    """
    create_asset_clicked = Signal()
    delete_asset_clicked = Signal()
    rename_asset_clicked = Signal()
    selected_asset_name_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        create_asset_btn = GreenButton(icon='plus',
                                       signal=self.create_asset_clicked,
                                       parent=self)
        create_asset_btn.setToolTip('Create a new Asset and its Root Limb')

        delete_asset_btn = RedButton(icon='minus',
                                     signal=self.delete_asset_clicked,
                                     parent=self)
        delete_asset_btn.setToolTip('Delete Asset Root Limb')

        rename_asset_btn = YellowButton(icon='set_value',
                                        signal=self.rename_asset_clicked,
                                        parent=self)
        rename_asset_btn.setToolTip('Rename Asset')

        self.setLayout(QGridLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        for column, (widget, stretch) in enumerate((
                (create_asset_btn, 0),
                (delete_asset_btn, 0),
                (self.asset_name_combo_box, 1),
                (rename_asset_btn, 0))):
            self.layout().addWidget(widget, 0, column)
            self.layout().setColumnStretch(column, stretch)
