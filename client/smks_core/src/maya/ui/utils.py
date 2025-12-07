from maya import cmds

# Pymel
from pymel.core.nodetypes import Transform

from smks_core.src.maya.ui.enums import SelectType
# Core - Utils
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER

# Maya
from smks_core.src.maya.scene import activate_selection_order_tracking

# Maya - Ui
from smks_core.src.maya.ui.messages import display_hud_message

# Core - Projects (Is it not weird that it's imported here?)
from smks_core.src.projects.JOBS.patches.config import WIRE_NAME

# Core - Qt
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


def add_geometries_to_wire(geometries, wire=WIRE_NAME):
    plr = plural(geometries, singular_noun='geometry')
    label = f'geometr{plr}'
    dialog = RoundedConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        for geometry in geometries:
            LOGGER.info(f'Adding geometry: {geometry} to wire: {wire}')
            if not isinstance(geometry, Transform):
                raise TypeError(f'Expected Transform, got: {geometry}')
            cmds.deformer(wire, edit=True, frontOfChain=True,
                          g=geometry.name())


def activate_selection_order_tracking_and_display_message(
        message: str='Now Tracking The Selection Order...'):
    """Activate Selection Order Tracking."""
    display_hud_message(message)
    activate_selection_order_tracking()


def set_select_type(select_type: SelectType):
    kwargs = {}
    if select_type is SelectType.ALL:
        kwargs["allObjects"] = True
    elif select_type is SelectType.NONE:
        kwargs["allObjects"] = False
    elif select_type is SelectType.HANDLE:
        kwargs["handle"] = True
    elif select_type is SelectType.JOINT:
        kwargs["joint"] = True
    elif select_type is SelectType.CURVE:
        kwargs["curve"] = True
    elif select_type is SelectType.SURFACE:
        kwargs["surface"] = True
    elif select_type is SelectType.DEFORMERS:
        kwargs["deformer"] = True
    elif select_type is SelectType.DYNAMIC:
        kwargs["dynamic"] = True
    elif select_type is SelectType.RENDERING:
        kwargs["rendering"] = True
    elif select_type is SelectType.MISCELLANEOUS:
        kwargs["miscellaneous"] = True

    print(f"{kwargs=}")
    cmds.selectType(**kwargs)