from maya import cmds
from pymel.core.nodetypes import Transform

from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.projects.JOBS.patches.config import WIRE_NAME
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
