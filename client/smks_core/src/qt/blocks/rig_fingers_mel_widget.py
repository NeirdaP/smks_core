import os
import traceback

from qtpy.QtWidgets import QGroupBox, QVBoxLayout

from maya import cmds, mel

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

from maya_tools.src.lib.mel_tools.utils import convertListToMelStringArr
from smks_core.src.maya.nodes.dag.hierarchy import get_full_hierarchy
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class RigFingersMelUiModel(object):
    """Rig Fingers Mel Ui Model."""

    def __init__(self):
        """Constructor."""
        super(RigFingersMelUiModel, self).__init__()
        self.wrist_joint = ''
        self.elbow_joint = ''


class RigFingersMelWidget(QGroupBox):
    """Automonk Mel."""

    def __init__(self, model, parent=None):
        """Constructor."""
        super().__init__(title='Fingers', parent=parent)

        self.model = model

        layout = QVBoxLayout()
        # layout.setSpacing(0)

        new_holders = []
        for joint in ('wrist', 'elbow'):
            item_type = '{} joint'.format(joint)
            holder = ItemInputWidget(icon=joint, transform_type=f'{joint} joint')
            holder.item_type = item_type
            new_holders.append(holder)
        self.wrist_joint_holder, self.elbow_joint_holder = new_holders

        layout.addWidget(self.wrist_joint_holder)
        layout.addWidget(self.elbow_joint_holder)

        for callback in (self._rig_fingers_mel, self._rig_fk_mel):
            button = SmartButton(callback)
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.wrist_joint_holder.set(self.controller.wrist_joint)
        self.elbow_joint_holder.set(self.controller.elbow_joint)

    def _get_inputs(self):
        self.controller.wrist_joint = self.wrist_joint_holder.get()
        self.controller.elbow_joint = self.elbow_joint_holder.get()
        LOGGER.debug(
            'self.controller.wrist_joint: {}'.format(self.controller.wrist_joint))
        LOGGER.debug(
            'self.controller.elbow_joint: {}'.format(self.controller.elbow_joint))

    def _rig_fingers_mel(self):
        """Rig fingers from wrist joints hierarchy"""
        LOGGER.debug('{}\nrig_fingers_mel'.format('-' * 80))

        self._get_inputs()

        if all([self.controller.wrist_joint, self.controller.elbow_joint]):
            LOGGER.debug('Launching amRigFingers...')
            try:
                mel.eval('source "am/amRigFingers.mel"; '
                         'amRigFingers("{}", "{}");'.format(
                        self.controller.wrist_joint,
                        self.controller.elbow_joint))
            except Exception:
                MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
                MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

                LOGGER.debug('MAYA_SCRIPT_PATH:')
                for path in MAYA_SCRIPT_PATH:
                    print(f'{SPACE}- {path}')
                traceback.print_exc()

        else:
            LOGGER.error(
                'Please provide both a wrist and an elbow joint first.')

    def _rig_fk_mel(self):
        """Apply FK Rigging to selected joint's hierarchy"""

        LOGGER.debug('{}\n_rig_fk_mel'.format('-' * 80))

        self._get_inputs()
        item_hierarchy = get_full_hierarchy(self.controller.wrist_joint)
        pure_hierarchy = cmds.ls(item_hierarchy, typ='joint')
        item_hierarchy_mel = convertListToMelStringArr(pure_hierarchy)
        mel.eval(f'source "am/amRigFk.mel"; amRigFk({item_hierarchy_mel});')
