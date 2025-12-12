"""References Ui Module."""
from qtpy.QtCore import Qt
from qtpy.QtGui import QPixmap
from qtpy.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QLabel, QGroupBox, QPushButton, QComboBox,
                            QLineEdit, QSpinBox)

from smks_core.src.smks_utils.colors import CssColor
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.naming.namespaces import check_namespace
from smks_core.src.pymel.core.nodes.selection import (get_selected_transforms,
                                            get_selected_reference,
                                            select_items)
from smks_core.src.maya.references.cmds import (rename_ref_node, get_ref_nodes,
                                                get_ref_root_nodes,
                                                get_ref_file_path,
                                                get_ref_namespace, edit_ref)
from smks_core.src.maya.tidy_items import tidy_asset
from smks_core.src.pipe.constants import ASSET_TYPES
from smks_core.src.pipe.path_utils import get_asset_file_path

from smks_core.src.smks_utils.files import check_file
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.styles.utils import get_style

from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.resources import get_icon_path_from_name


class EditDialog(QDialog):
    """Edit Dialog."""

    def __init__(self, parameters, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)

        self.setWindowTitle('Edit Reference Dialog')
        self.setWindowIcon(SmartIcon('edit'))
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)

        red = CssColor.RED.value
        green = CssColor.GREEN.value
        yellow = CssColor.YELLOW.value

        self.setStyleSheet(get_style(font='bold'))

        layout = QVBoxLayout()

        # Label ---------------------------------------------------------------

        title_layout = QGridLayout()
        title_layout.setColumnStretch(1, 100)

        center_layout = QVBoxLayout()

        warning_label1 = QLabel()
        warning_label2 = QLabel()
        icon_path = get_icon_path_from_name('warning')
        warning_pixmap = QPixmap(icon_path)
        warning_label1.setPixmap(warning_pixmap)
        warning_label1.setAlignment(Qt.AlignLeft)

        warning_label2.setPixmap(warning_pixmap)
        warning_label2.setAlignment(Qt.AlignRight)

        main_label = QLabel('You are about to edit a reference node')
        main_label.setAlignment(Qt.AlignCenter)
        main_label.setStyleSheet(f'QLabel {{color: {yellow}}}')

        tooltip_layout = QGridLayout()
        settings = (('The following', None),
                    ('Current Values', red),
                    ('Will be changed into', None),
                    ('New Values', green))

        tooltip_layout.setColumnStretch(0, 50)
        tooltip_layout.setColumnStretch(5, 50)
        for i, (text, color) in enumerate(settings):
            column = i + 1
            label = QLabel(text)
            label.setStyleSheet(f'QLabel {{color: {color}}}')
            tooltip_layout.addWidget(label, 0, column)
        center_layout.addWidget(main_label)
        center_layout.addLayout(tooltip_layout)

        title_layout.addWidget(warning_label1, 0, 0)
        title_layout.addLayout(center_layout, 0, 1)
        title_layout.addWidget(warning_label2, 0, 2)

        layout.addLayout(title_layout)

        h_box_layout = QHBoxLayout()
        grid_layout = QGridLayout()
        grid_layout.setColumnStretch(1, 50)
        grid_layout.setColumnStretch(5, 50)
        for i, (label, (curr, new)) in enumerate(parameters):
            row = i
            title_lbl = QLabel(f'{label}:')
            old_lbl = QLabel(curr)
            old_lbl.setStyleSheet(f'QLabel {{color: {red}}}')
            if new != curr:
                new_lbl = QLabel(f'{new}')
                new_lbl.setStyleSheet(f'QLabel {{color: {green}}}')
            else:
                new_lbl = QLabel(new)
            grid_layout.addWidget(title_lbl, row, 0)
            if label != 'File Path':
                grid_layout.addWidget(old_lbl, row, 2)
                grid_layout.addWidget(QLabel('>>'), row, 3)
                grid_layout.addWidget(new_lbl, row, 4)

        h_box_layout.addLayout(grid_layout)
        # h_box_layout.addStretch()
        layout.addLayout(h_box_layout)
        layout.addWidget(old_lbl)
        layout.addWidget(new_lbl)
        # ----------------------------------------------------------------------

        # Buttons -------------------------------------------------------------
        buttons_layout = QHBoxLayout()
        settings = (('Ok', green, self.accept),
                    ('Cancel', red, self.reject))
        for label, color, callback in settings:
            button = QPushButton(label)
            button.clicked.connect(callback)
            button.setStyleSheet(get_style(bg_color=color,
                                           text_color=StyleColor.DARK_GREY,
                                           font='bold'))
            buttons_layout.addWidget(button)
        layout.addLayout(buttons_layout)
        # ----------------------------------------------------------------------

        self.setLayout(layout)


class KabarefWidget(MayaWidget):
    """References Ui Class."""

    ui_name = 'Kabaref Manager'

    @staticmethod
    def _tidy_root_nodes():
        """Tidy selected asset root node under a proper asset group."""
        selected_items = get_selected_transforms()
        if not selected_items:
            LOGGER.error('Please select a root item first!')
        for item in selected_items:
            tidy_asset(item)

    @staticmethod
    def _rename_ref_nodes_from_namespace():
        """
        Rename selected ref nodes according to their associated namespace.
        """
        selected_items = get_selected_reference()
        if not selected_items:
            LOGGER.error('Please select a reference item first!')
            return
        for item in selected_items:
            rename_ref_node(item)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self.setWindowIcon(SmartIcon('kabaref'))

        self.auto_tidy_asset = True
        self.red = CssColor.RED.value
        self.green = CssColor.GREEN.value

        layout = QVBoxLayout()

        # Reference -----------------------------------------------------------
        ref_properties_group_box = QGroupBox()
        ref_layout = QVBoxLayout()

        ref_nodes_layout = QGridLayout()
        ref_nodes_layout.setColumnStretch(0, 100)

        self.ref_combo_box = QComboBox()
        ref_nodes_layout.addWidget(self.ref_combo_box, 0, 0)

        settings = ((self._refresh_ref_nodes, 'refresh'),
                    (self._select_ref_node, 'select'))
        for i, (callback, icon) in enumerate(settings):
            button = SmartButton(callback=callback, label=False,
                                 icon=SmartIcon(icon))
            ref_nodes_layout.addWidget(button, 0, i + 1)

        settings = (('Ref Node', ref_nodes_layout),
                    ('Namespace', QLabel),
                    ('Path', QLabel),
                    ('Asset', None),
                    ('New Namespace', QLabel),
                    ('New Path', QLabel))
        lines = []
        properties_layout = QGridLayout()
        properties_layout.setColumnStretch(1, 100)
        for i, (element, widget_type) in enumerate(settings):
            label = QLabel('{}:'.format(element))
            properties_layout.addWidget(label, i, 0)
            if i:
                if widget_type:
                    widget = widget_type()
                    properties_layout.addWidget(widget, i, 1)
                    lines.append(widget)
            else:
                properties_layout.addLayout(widget_type, i, 1)
        self.current_ns_lbl = lines[0]
        self.file_path_lbl = lines[1]
        self.new_ns_lbl = lines[2]
        self.new_file_path_lbl = lines[3]

        settings = (QComboBox, QLineEdit, QLabel, QSpinBox)
        lines = []
        edit_layout = QGridLayout()
        edit_layout.setColumnStretch(1, 80)
        edit_layout.setColumnStretch(3, 20)
        for i, widget_type in enumerate(settings):
            h_layout = QHBoxLayout()
            label = QLabel()
            if widget_type is QLabel:
                widget = widget_type('_id')
            else:
                widget = widget_type()
                lines.append(widget)
            h_layout.addWidget(widget)
            edit_layout.addLayout(h_layout, 0, i)
        self.type_combo_box, self.asset_line, self.id_line = lines
        self.type_combo_box.addItems(ASSET_TYPES)
        self.type_combo_box.currentIndexChanged[str].connect(
            self._update_asset_type)

        self.asset_line.textChanged.connect(self._update_asset_name)
        self.id_line.valueChanged.connect(self._update_id)

        properties_layout.addLayout(edit_layout, 3, 1)
        ref_properties_group_box.setLayout(ref_layout)

        self.edit_ref_button = SmartButton(callback=self._edit_reference,
                                           icon=SmartIcon('edit'))

        ref_layout.addLayout(properties_layout)

        ref_layout.addWidget(self.edit_ref_button)
        # ---------------------------------------------------------------------

        # Tool Buttons --------------------------------------------------------
        tools_layout = QGridLayout()
        tools_label = QLabel()
        tools_label.setToolTip('Tools')
        icon_path = get_icon_path_from_name('tool')
        tools_pixmap = QPixmap(icon_path)
        tools_label.setPixmap(tools_pixmap)
        tools_layout.addWidget(tools_label, 0, 0)
        callbacks = (
            (self._tidy_root_nodes, 'tidy'),
            (self._rename_ref_nodes_from_namespace, 'reference'),
            (self._list_root_nodes, 'root'))
        for i, (callback, icon) in enumerate(callbacks):
            column = i + 1
            tools_layout.addWidget(SmartButton(callback=callback,
                                               icon=SmartIcon(icon)), 0, column)
            tools_layout.setColumnStretch(column, 33)
        # ---------------------------------------------------------------------

        layout.addWidget(ref_properties_group_box)
        layout.addLayout(tools_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self._refresh_ref_nodes()
        self.ref_combo_box.currentIndexChanged[str].connect(
            self._update_properties)
        for i in (1, 0):
            self.ref_combo_box.setCurrentIndex(i)

    def _check_file_path(self):
        new_file_path = self._get_new_file_path()
        LOGGER.debug('new_file_path: {}'.format(new_file_path))
        self.new_file_path_lbl.setText(new_file_path)
        state = check_file(new_file_path)
        condition = 'does not ' * (1 - state)
        _plural = 's' * state
        message = f'File {condition}exist{_plural}.'
        color = str(self.green * state + self.red * (1 - state))
        self.new_file_path_lbl.setStyleSheet(f"QLabel {{color: {color}}}")
        self.new_file_path_lbl.setToolTip(message)
        LOGGER.debug(message)
        return state

    def _check_namespace(self):
        new_namespace = self._get_new_namespace()
        LOGGER.debug('new_namespace: {}'.format(new_namespace))
        self.new_ns_lbl.setText(new_namespace)
        state = 1 - check_namespace(new_namespace)
        condition = 'does not' * state + 'already' * (1 - state)
        _plural = 's' * (1 - state)
        message = f'Namespace {condition} exist{_plural}.'
        color = str(self.green * state + self.red * (1 - state))
        self.new_ns_lbl.setStyleSheet(f"QLabel {{color: {color}}}")
        self.new_ns_lbl.setToolTip(message)
        LOGGER.debug(message)
        return state

    def _update_button_state(self):
        # valid_path = self._check_file_path()
        # valid_namespace = self._check_namespace()
        error = False
        if not self._check_file_path():
            LOGGER.error('New file_path is not valid.')
            error = True
        if not self._check_namespace():
            LOGGER.error('New namespace is not valid')
            error = True
        if error:
            self.edit_ref_button.setEnabled(False)
            return
        else:
            LOGGER.debug('Both file path and namespace are valid.')
            self.edit_ref_button.setEnabled(True)

    def _update_asset_name(self, asset_name):
        LOGGER.debug('asset_name is now: {}'.format(asset_name))
        self._update_button_state()

    def _update_asset_type(self, asset_type):
        LOGGER.debug('asset_type is now: {}'.format(asset_type))
        self._update_button_state()

    def _update_id(self, value):
        LOGGER.debug('asset_id is now: {}'.format(value))
        self._update_button_state()

    def _refresh_ref_nodes(self):
        """Refresh Reference Nodes."""
        scene_references = get_ref_nodes()
        self.ref_combo_box.clear()
        for ref in scene_references:
            self.ref_combo_box.addItem(SmartIcon('reference'), ref)

    def _select_ref_node(self):
        """Select Ref Node."""
        select_items([self.ref_combo_box.currentText()])

    def _list_root_nodes(self):
        ref_node = self.ref_combo_box.currentText()
        root_nodes = get_ref_root_nodes(ref_node)
        # plural = False
        # if root_nodes:
        #     if len(root_nodes):
        #         plural = True
        LOGGER.debug(f"Reference '{ref_node}' has {len(root_nodes)} root "
                     f"node{plural(root_nodes)}:")
        for root_node in root_nodes:
            LOGGER.debug('{}- {}'.format(root_node))

    def _get_asset_from_ref(self):
        ref_node = self.ref_combo_box.currentText()
        file_path = get_ref_file_path(ref_node)
        asset = get_scene_info('asset', path=file_path)
        return asset

    def _update_properties(self, ref_node):
        # self.ref_node_lbl.setText(ref_node)

        namespace = get_ref_namespace(ref_node)
        LOGGER.debug('namespace: {}'.format(namespace))
        self.current_ns_lbl.setText(namespace)

        file_path = get_ref_file_path(ref_node)
        LOGGER.debug('file_path: {}'.format(file_path))
        self.file_path_lbl.setText(file_path)

        asset_type = get_scene_info('asset_type', path=file_path)
        self.type_combo_box.setCurrentIndex(ASSET_TYPES.index(asset_type))

        asset_name, asset_id = namespace.split('_id')
        self.asset_line.setText(asset_name)
        self.id_line.setValue(int(asset_id))

    def _get_new_namespace(self):
        return '_id'.join(
            [self.asset_line.text(), str(self.id_line.value())])

    def _get_new_node_name(self):
        return '{}RN'.format(self._get_new_namespace())

    def _get_new_file_path(self):
        # ref_node = self.ref_combo_box.currentText()
        asset = self.asset_line.text()
        # curr_file_path = self.file_path_lbl.text()
        asset_type = self.type_combo_box.currentText()
        new_file_path = get_asset_file_path(asset, asset_type=asset_type)
        LOGGER.debug('new_file_path:{}'.format(new_file_path))
        return new_file_path

    def _edit_reference(self):
        """Replace selected reference with given Asset and Id."""
        curr_node_name = self.ref_combo_box.currentText()
        new_node_name = self._get_new_node_name()
        LOGGER.debug('curr_node_name: {}'.format(curr_node_name))
        LOGGER.debug('new_node_name: {}'.format(new_node_name))

        curr_file_path = self.file_path_lbl.text()
        new_file_path = self._get_new_file_path()
        LOGGER.debug('curr_file_path: {}'.format(curr_file_path))
        LOGGER.debug('new_file_path: {}'.format(new_file_path))

        # curr_asset_type = path_tools.get_scene_info(
        #     'asset_type', path=curr_file_path)
        # new_asset_type = path_tools.get_scene_info(
        #     'asset_type', path=new_file_path)

        current_namespace = self.current_ns_lbl.text()
        new_namespace = self._get_new_namespace()
        LOGGER.debug('current_namespace: {}'.format(current_namespace))
        LOGGER.debug('new_namespace: {}'.format(new_namespace))

        # message = (
        #     "You are about to replace reference node '{}' with:"
        #     "\nnode_name: {}"
        #     "\nfile_path: {}"
        #     "\nnamespace: {}"
        #     "\n Do you want to continue?"
        #     .format(
        #       curr_node_name, new_node_name, new_file_path, new_namespace)
        # )

        parameters = [
            ('Node name', (curr_node_name, new_node_name)),
            ('Namespace', (current_namespace, new_namespace)),
            ('File Path', (curr_file_path, new_file_path))]
        self.confirm_dialog = EditDialog(parameters)
        if self.confirm_dialog.exec_():
            new_ref_node = edit_ref(ref_node=curr_node_name,
                                    file_path=new_file_path,
                                    namespace=new_namespace,
                                    node_name=new_node_name)
            if self.auto_tidy_asset:
                root_nodes = get_ref_root_nodes(new_ref_node)
                for root_node in root_nodes:
                    tidy_asset(root_node)
            self._update_button_state()
        else:
            LOGGER.warning('Cancelled by user.')
