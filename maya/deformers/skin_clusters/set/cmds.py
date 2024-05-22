from maya import mel, cmds as mc

from smks_core.logging import LOGGER


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    mc.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(mc.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


def get_skin_cluster_from_selection(sel):
    cplist = mc.polyListComponentConversion(sel, tv=1)
    obj = list(set([a.split('.')[0] for a in cplist]))
    return [i for j in tuple(mc.ls(mc.listHistory(a), typ='skinCluster')
                             for a in obj)
            for i in j]


def reset_skin(deform: list=None, color_mode: str='seq_idx',
               fromsel: bool=True):
    """
    Refresh bind pre-matrices of given skinClusters.
    Args:
        deform: List of skinClusters
        color_mode:
        fromsel: Get skinClusters to process from current selection

    Returns:
    """
    sel = mc.ls(sl=1)
    maya_version = mc.about(v=1)
    all_infs = []

    if fromsel:
        deform = get_skin_cluster_from_selection(sel)

    for item in deform:
        infs = mc.skinCluster(item, q=1, inf=1)
        all_infs += infs

        dagpose = mc.listConnections(infs, t='dagPose')
        if dagpose:
            mc.delete(dagpose)

        # Get number of used influence from last matrix attribute index
        macount = int(
            mc.listAttr(item + '.ma', m=1)[-1].split('[')[1][:-1]) + 1

        # Get ordered list of influences including disconnected matrix input
        ma = [a[0] for a in (
            mc.listConnections(item + '.ma[{0}]'.format(i), s=1, d=0) or ['']
            for i in range(macount))]
        infidx = [ma.index(i) for i in infs]

        for i, inf in enumerate(infs):
            wim = mc.getAttr(inf + '.wim')
            if mc.getAttr('{}.pm[{}]'.format(item, infidx[i]), se=1):
                mc.setAttr(
                    '{}.pm[{}]'.format(item, infidx[i]), typ='matrix', *wim)
            if not mc.objExists(inf + '.liw'):
                mc.addAttr(
                    inf, ln='lockInfluenceWeights', sn='liw', at='bool',
                    ci=True, min=0, max=1)
            try:
                mc.connectAttr(inf + '.liw', '{}.lw[{}]'.format(
                    item, infidx[i]), f=True)
                mc.connectAttr(inf + '.obcc', '{}.ifcl[{}]'.format(
                    item, infidx[i]), f=True)
            except Exception as e:
                pass

        # New oddity in Maya 2016 ...
        if int(maya_version) >= 2016:
            mc.skinCluster(item, e=1, rbm=True)

        # Refresh geometry matrix
        geo = mc.skinCluster(item, q=1, g=1)
        if geo:
            gm = mc.getAttr(geo[0] + '.wm')
            if mc.getAttr('{}.gm'.format(item), se=1):
                mc.setAttr(item + '.gm', *gm, type='matrix')

        print(item + ' reset done.')

    mc.select(all_infs, r=1)
    mc.dagPose(sl=True, s=1, bp=True, n='bindPose1')

    mc.select(sel, r=1)
