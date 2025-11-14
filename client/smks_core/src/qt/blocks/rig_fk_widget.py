"""Rig Fk Ui Module."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.pymel.core.fk_chain_rig_builder import FkChainRigBuilder
from smks_core.src.smks_utils.python.properties import ctrl_property
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class RigFkChainWidget(QWidget):
    """Rig Fk Chain."""
    default_add_mult_state = ctrl_property('default_add_mult_state')
    default_add_controllers_state = ctrl_property(
        'default_add_controllers_state')
    default_root_item = ctrl_property('default_root_item')
    default_leader_objects = ctrl_property('default_leader_objects')

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.controller = controller

        self.setLayout(QVBoxLayout())

        # Item inputs
        v_layout = QVBoxLayout()
        settings = (('fk_chain', True), ('root', False), ('sequence', True))

        holder_widgets = []
        for icon, multi in settings:
            holder = ItemInputWidget(icon=icon, transform_type='transform', multi=multi)
            v_layout.addWidget(holder)
            holder_widgets.append(holder)

        self.leader_objects_holder = holder_widgets[0]
        self.root_item_holder = holder_widgets[1]
        self.items_sequence_holder = holder_widgets[2]

        cb_layout = QHBoxLayout()
        settings = (('Add Mult', self.default_add_mult_state),
                    ('Add Controllers', self.default_add_controllers_state))
        for label, default_value in settings:
            check_box = QCheckBox()
            check_box.setChecked(default_value)
            cb_layout.addWidget(check_box)

        rig_ik_chain_button = ExpandingButton(self._rig_fk_chain,
                                              SmartIcon('fk_chain'))

        self.layout().addLayout(v_layout)
        self.layout().addLayout(cb_layout)
        self.layout().addWidget(rig_ik_chain_button)
        self.layout().addStretch()
        #######################################################################

        self._initialize()

    def _initialize(self):
        self.root_item_holder.set(self.default_root_item)
        self.leader_objects_holder.set(self.default_leader_objects)

    @property
    def root_item(self):
        return self.root_item_holder.get()

    @property
    def leader_objects(self):
        return self.leader_objects_holder.get()

    @property
    def items_sequence(self):
        """
        Use the optional item sequence if items are not all part of the same
        simple hierarchy chain.
        """
        return self.items_sequence_holder.get()

    @property
    def add_mult(self):
        return self.add_mult_cb.isChecked()

    @property
    def add_controllers(self):
        return self.add_controllers_cb.isChecked()

    def _rig_fk_chain(self):
        """
        Create controllers for selected joints that drive the entire chain
        example: Drive a chain of 30 joints with only 5 leader controllers
        """
        builder = FkChainRigBuilder(masters=self.controller.leader_items,
                                    root_override=self.controller.root_item,
                                    items_sequence=self.controller.items_sequence,
                                    add_mult=self.controller.add_mult,
                                    add_controllers=self.controller.add_controllers)
        builder.run()
