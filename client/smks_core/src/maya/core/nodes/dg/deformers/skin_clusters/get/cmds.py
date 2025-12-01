# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.exceptions import NoSkinClusterError


def get_skin_clusters_from_selection(sel=None) -> list:
    if not sel:
        sel = cmds.ls(sl=1)
    assert sel,f'Expected sel, got: {sel}'
    cplist = cmds.polyListComponentConversion(sel, tv=1)
    obj = list(set([a.split('.')[0] for a in cplist]))

    skin_clusters_list = [
        i for j in
        tuple(cmds.ls(cmds.listHistory(a), typ='skinCluster') for a in obj)
        for i in j]
    LOGGER.info(f'skin_clusters_list: {skin_clusters_list}')
    if not skin_clusters_list:
        raise NoSkinClusterError(f'Expected skinCluster from {sel}, '
                                 f'got: {skin_clusters_list}.')
    return skin_clusters_list
