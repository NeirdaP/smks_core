from maya import cmds
from smks_core.logging import LOGGER


def get_bcs_nodes():
    bcs_nodes = cmds.ls(type='DPK_bcs')
    LOGGER.info('{} DPK_bcs nodes were found un the scene'.format(
        len(bcs_nodes)))
    return bcs_nodes


def clean_bcs_nodes(bcs_nodes=[]):
    """
    Remove every bcs_node from the current scene
    """
    if not bcs_nodes:
        bcs_nodes = get_bcs_nodes()
    cmds.delete(bcs_nodes)
