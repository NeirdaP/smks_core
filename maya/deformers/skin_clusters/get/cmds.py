from maya import cmds as mc

from smks_core.exceptions import NoSkinClusterError
from smks_core.logging import LOGGER


def get_skin_clusters_from_selection(sel=None) -> list:
    if not sel:
        sel = mc.ls(sl=1)
    assert sel,f'Expected sel, got: {sel}'
    cplist = mc.polyListComponentConversion(sel, tv=1)
    obj = list(set([a.split('.')[0] for a in cplist]))

    skin_clusters_list = [
        i for j in
        tuple(mc.ls(mc.listHistory(a), typ='skinCluster') for a in obj)
        for i in j]
    LOGGER.info(f'skin_clusters_list: {skin_clusters_list}')
    if not skin_clusters_list:
        raise NoSkinClusterError(f'Expected skinCluster from {sel}, '
                                 f'got: {skin_clusters_list}.')
    return skin_clusters_list
