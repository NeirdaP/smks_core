# Qtpy
from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                            QCheckBox)

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.blendshape_utils import (
    copy_blendshape_node, extract_blendshapes_from_item)

# Core - Qt
from smks_core.src.qt import decorators
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton

# Core - Pymel
from smks_core.src.pymel.core.nodes.blendshape_utils import (remote_blendshapes,
                                                             add_smart_input_blendshapes)
from smks_core.src.maya.core.nodes.dg.deformers.blendshape_utils import (
    get_blendshapes_nodes_from_item)
from smks_core.src.pymel.core.utils import (get_item_blendshapes,
                                            get_all_static_blendshapes)
from smks_core.src.pymel.core.nodes.selection import (get_selected_items,
                                            get_selected_meshes, select_items)


class BlendShapesDialogModel:
    def __init__(self):
        print('BlendShapesDialogModel')
        self.selected_items = []
        self.selected_item = ''
        self.bs_nodes = []

        self.remote_bs_node = ''
        self.remote_bs_grp = ''
        self.base_item = ''
        self.remote_item = ''
        self.remote_factor = 0.1
        self.extract_weight_values = [1]
        self.preserve_current_weights = 0


class BlendShapesWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'blendshapes_dialog'

    def __init__(self, model_instance):
        self.model = model_instance

        super().__init__()

        self.resize(350, 10)
        # Main Layout ---------------------------------------------------------
        layout = QVBoxLayout()

        # Source item Layout --------------------------------------------------
        source_item_layout = QHBoxLayout()

        source_item_btn = SmartButton(self._load_source_item)

        self._source_item_line = QLineEdit(self.model.selected_item)
        self._source_item_line.setReadOnly(True)
        self._source_item_line.textChanged.connect(
            self._source_item_line_text_changed)
        source_item_layout.addWidget(source_item_btn)
        source_item_layout.addWidget(self._source_item_line)
        # ----------------------------------------------------------------------

        # BsNodes Layout ------------------------------------------------------
        bs_nodes_layout = QHBoxLayout()

        source_blendshape_label = QLabel('Associated bsNodes')
        bs_nodes_layout.addWidget(source_blendshape_label)

        self._bs_nodes_amount_line = QLineEdit()
        self._bs_nodes_amount_line.setMaximumWidth(50)
        self._bs_nodes_amount_line.setReadOnly(True)
        bs_nodes_layout.addWidget(self._bs_nodes_amount_line)

        self._bs_nodes_line = QLineEdit()
        self._bs_nodes_line.setReadOnly(True)
        bs_nodes_layout.addWidget(self._bs_nodes_line)
        # ----------------------------------------------------------------------

        # Select Button ------------------------------------------------------
        select_bs_node_btn = SmartButton(self._select_bs_node)
        # ----------------------------------------------------------------------

        current_weights_tooltip = ('''
            Check this if you want to keep the current weights settings, or
            uncheck if you want every shape to be reset to 0 before extraction.
        ''')
        extract_settings_layout = QHBoxLayout()

        keep_current_weights_layout = QHBoxLayout()
        self.keep_current_weights_check_box = QCheckBox()
        self.keep_current_weights_check_box.stateChanged.connect(
            self._update_keep_current_weights)
        self.keep_current_weights_check_box.setToolTip(current_weights_tooltip)
        self.keep_current_weights_check_box.setChecked(
            self.model.preserve_current_weights)

        extract_weight_values_label = QLabel('Extract Weight Values')
        extract_weight_values_label.setToolTip(
            self._update_extract_weight_values.__doc__)

        extract_weight_values_str = [
            str(v) for v in self.model.extract_weight_values]
        extract_weight_values = ','.join(extract_weight_values_str)
        self.extract_weight_values_line = QLineEdit(
            extract_weight_values)
        self.extract_weight_values_line.textChanged.connect(
            self._update_extract_weight_values)
        self.extract_weight_values_line.setToolTip(
            self._update_extract_weight_values.__doc__)

        validator = QDoubleValidator()
        self.extract_weight_values_line.setValidator(validator)

        keep_current_weights_label = QLabel('Keep Current Weights')
        keep_current_weights_label.setToolTip(current_weights_tooltip)

        keep_current_weights_layout.addWidget(
            self.keep_current_weights_check_box)
        keep_current_weights_layout.addWidget(keep_current_weights_label)
        keep_current_weights_layout.addStretch()

        extract_settings_layout.addWidget(extract_weight_values_label)
        extract_settings_layout.addWidget(self.extract_weight_values_line)
        extract_settings_layout.addLayout(keep_current_weights_layout)

        # BsNodes Layout ------------------------------------------------------
        extract_blendshapes_btn = SmartButton(self._extract_blendshapes)
        # ----------------------------------------------------------------------

        # bs group ------------------------------------------------------------
        remote_bs_layout = QHBoxLayout()

        bs_grp_btn = SmartButton(self._load_bs_grp)

        self._remote_bs_grp_line = QLineEdit()
        self._remote_bs_grp_line.setReadOnly(True)

        remote_bs_layout.addWidget(bs_grp_btn)
        remote_bs_layout.addWidget(self._remote_bs_grp_line)
        # ----------------------------------------------------------------------

        # bs_layout -----------------------------------------------------------
        base_item_layout = QHBoxLayout()

        base_item_btn = SmartButton(self._load_base_item)

        self._base_item_line = QLineEdit()
        self._base_item_line.setReadOnly(True)

        base_item_layout.addWidget(base_item_btn)
        base_item_layout.addWidget(self._base_item_line)
        # ----------------------------------------------------------------------

        # remote_item ---------------------------------------------------------
        remote_item_layout = QHBoxLayout()

        remote_item_btn = SmartButton(self._load_remote_item)

        self._remote_item_line = QLineEdit()
        self._remote_item_line.setReadOnly(True)

        remote_item_layout.addWidget(remote_item_btn)
        remote_item_layout.addWidget(self._remote_item_line)
        # ----------------------------------------------------------------------

        layout.addLayout(source_item_layout)
        layout.addLayout(bs_nodes_layout)
        layout.addWidget(select_bs_node_btn)
        layout.addLayout(extract_settings_layout)
        layout.addWidget(extract_blendshapes_btn)
        layout.addLayout(remote_bs_layout)
        layout.addLayout(base_item_layout)
        layout.addLayout(remote_item_layout)

        for callback in (self._remote_blendshapes_from_bs_node,
                         self._copy_blendshape_node,
                         self._add_input_blendshapes,
                         self._select_item_blendshapes):
            layout.addWidget(SmartButton(callback))
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    @property
    def selected_items(self):
        return get_selected_items()

    @property
    def selected_meshes(self):
        return get_selected_meshes()

    @property
    def selected_deformables(self):
        return get_selected_meshes()
        selected_deformables = get_selected_deformables()
        LOGGER.debug('{} deformable items are selected'.format(
            len(selected_deformables)))
        if not self.selected_deformables:
            raise RuntimeError(
                'Please select at least one deformable item first.')
        return selected_deformables

    @property
    def selected_item(self):
        return self.selected_items[0]

    @property
    def base_item(self):
        return self.model.base_item

    @base_item.setter
    def base_item(self, item_name):
        self.model.base_item = item_name
        print(('self.model.base_item: {}'.format(self.model.base_item)))
        self._update_base_item_line()

    @property
    def create_set(self):
        return True

    @property
    def remote_item(self):
        return self.model.base_item

    @remote_item.setter
    def remote_item(self, item_name):
        self.model.remote_item = item_name
        print(('self.model.remote_item: {}'.format(self.model.remote_item)))
        self._update_remote_item_line()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    #
    def _initialize(self):
        self._update_source_item_line()
        self._update_bs_nodes_amount_line()
        self._update_bs_nodes_line()
        self._update_remote_bs_grp_line()
        self._update_base_item_line()
        self._update_remote_item_line()

    # update QLineEdit callbacks ----------------------------------------------
    def _update_source_item_line(self):
        self._source_item_line.setText(self.model.selected_item)

    def _update_bs_nodes_amount_line(self):
        self._bs_nodes_amount_line.setText(str(len(self.model.bs_nodes)))

    def _update_bs_nodes_line(self):
        if self.model.bs_nodes:
            self._bs_nodes_line.setText(self.model.bs_nodes[0])

    def _update_remote_bs_grp_line(self):
        self._remote_bs_grp_line.setText(self.model.remote_bs_grp)

    def _update_base_item_line(self):
        self._base_item_line.setText(self.base_item)

    def _update_remote_item_line(self):
        self._remote_item_line.setText(self.remote_item)

    # QLineEdit text changed callbacks ----------------------------------------
    def _source_item_line_text_changed(self):
        self.model.bs_nodes = get_blendshapes_nodes_from_item(
                self.model.selected_item)
        print('bs_nodes: {}'.format(len(self.model.bs_nodes)))

        if self.model.bs_nodes:
            self._update_bs_nodes_amount_line()
            self._update_bs_nodes_line()

#  __       ___ ___  __           __                  __        __        __
# |__) |  |  |   |  /  \ |\ |    /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
# |__) \__/  |   |  \__/ | \|    \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
#
    @decorators.show_error_dialog
    def _load_source_item(self):
        if self.selected_items:
            LOGGER.debug('self.selected_item: {}'.format(self.selected_item))
            self._update_source_item_line()

    @decorators.show_error_dialog
    def _load_bs_grp(self):
        if self.selected_items:
            self.model.remote_bs_grp = self.selected_item
            print(('self.model.remote_bs_grp: {}'.format(
                self.model.remote_bs_grp)))
            self._update_remote_bs_grp_line()

    @decorators.show_error_dialog
    def _load_base_item(self):
        self.base_item = self.selected_item

    @decorators.show_error_dialog
    def _load_remote_item(self):
        self.remote_item = self.selected_item

    @decorators.show_error_dialog
    def _select_bs_node(self):
        select_items(self.model.bs_nodes)

    @decorators.show_error_dialog
    def _extract_blendshapes(self):
        if not self.model.bs_nodes:
            LOGGER.error('Please Load an item deformed by a blendShape node '
                         'first!')
        for bs_node in self.model.bs_nodes:
            bs_names = extract_blendshapes_from_item(
                str(self.model.selected_item),
                values=self.model.extract_weight_values,
                preserve_current_weights=self.model.preserve_current_weights)
            LOGGER.debug(f'Extracted {len(bs_names)} blendShapes')

    @decorators.show_error_dialog
    def _remote_blendshapes_from_bs_node(self):
        remote_blendshapes(bs_node=self.model.remote_bs_node,
                           bs_grp=self.model.remote_bs_grp,
                           base_item=self.model.base_item,
                           remote_item=self.model.remote_item,
                           remote_factor=self.model.remote_factor)

    @decorators.show_error_dialog
    def _update_keep_current_weights(self, state):
        self.model.preserve_current_weights = state

    @decorators.show_error_dialog
    def _update_extract_weight_values(self, text):
        """
        Update Extract Weight Values.

        Specify values (separated by ,) to extract the blendshape at.
        Default is set to 1 only.
        """
        self.model.extract_weight_values = [int(v) for v in text.split(',')]
        LOGGER.debug(
            'self.model.extract_weight_values: {}'.format(
                self.model.extract_weight_values))

    @decorators.show_error_dialog
    def _add_input_blendshapes(self):
        LOGGER.info('self.selected_deformables: {}'.format(
            self.selected_deformables))
        add_smart_input_blendshapes(self.selected_deformables)

    @decorators.show_error_dialog
    def _copy_blendshape_node(self):
        """Copy Blendshape Node."""
        if not self.selected_meshes:
            raise RuntimeError(
                "No meshes Selected. You must select first the "
                "source geometry, and then the destination geometry.")

        if len(self.selected_meshes) < 2:
            raise RuntimeError(
                "Less than 2 items selected. You must select first the "
                "source geometry, and then the destination geometry.")

        source_item = self.selected_meshes[0]
        LOGGER.debug('source_item: {}'.format(source_item))
        destination_item = self.selected_meshes[1]
        LOGGER.debug('destination_item: {}'.format(destination_item))

        # source_bsnodes = deformers.get_related_deformer(
        #     item=source_item, deformer_type='blendshape')
        source_bs_nodes = get_blendshapes_nodes_from_item(source_item)
        if not source_bs_nodes:
            raise RuntimeError(
                "No blendshape node found from source item: '{}'.".format(
                    source_item))

        confirm_dialog = RoundedConfirmDialog(
            "You are about to replicate {} blendshape nodes from item: {}"
            "\n{}\nOnto item: {}".format(
                len(source_bs_nodes),
                source_item,
                source_bs_nodes,
                destination_item))
        if not confirm_dialog.exec_():
            raise RuntimeError('Aborted by User')

        related_blendShape_nodes = copy_blendshape_node(
            blendshape_nodes=source_bs_nodes,
            destination_item=destination_item)
        for related_blendShape_node in related_blendShape_nodes:
            print(related_blendShape_node)

    @decorators.show_error_dialog
    def _get_all_static_blendshapes(self):
        get_all_static_blendshapes(create_set=self.create_set)

    @decorators.show_error_dialog
    def _select_item_blendshapes(self):
        item_blendshapes = get_item_blendshapes(self.selected_item)
        select_items(item_blendshapes)
