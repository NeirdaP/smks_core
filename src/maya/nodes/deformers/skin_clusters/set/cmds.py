from maya import mel, cmds as mc

from smks_core.src.logging.singletons import LOGGER


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    mc.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(mc.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


def reset_skin_cluster(skin_clusters_list: list=None,
                       color_mode: str= 'seq_idx'):
    """
    Refresh bind pre-matrices of given skinClusters.
    Args:
        skin_clusters_list: List of skinClusters
        color_mode:

    Returns:
    """
    assert skin_clusters_list, (f'Expected skin_clusters_list, got: '
                                f'{skin_clusters_list}')

    maya_version = mc.about(v=1)

    all_infs = []
    for skin_cluster in skin_clusters_list:
        infs = mc.skinCluster(skin_cluster, q=1, inf=1)
        assert infs, f'Expected infs, got: {infs}'
        all_infs += infs

        dagpose = mc.listConnections(infs, t='dagPose')
        if dagpose:
            mc.delete(dagpose)

        # Get number of used influence from last matrix attribute index
        macount = int(
            mc.listAttr(skin_cluster + '.ma', m=1)[-1].split('[')[1][:-1]) + 1

        # Get ordered list of influences including disconnected matrix input
        ma = [a[0] for a in (
            mc.listConnections(skin_cluster + '.ma[{0}]'.format(i), s=1, d=0) or ['']
            for i in range(macount))]
        infidx = [ma.index(i) for i in infs]

        for i, inf in enumerate(infs):
            wim = mc.getAttr(inf + '.wim')
            if mc.getAttr('{}.pm[{}]'.format(skin_cluster, infidx[i]), se=1):
                mc.setAttr(
                    '{}.pm[{}]'.format(skin_cluster, infidx[i]), typ='matrix', *wim)
            if not mc.objExists(inf + '.liw'):
                mc.addAttr(
                    inf, ln='lockInfluenceWeights', sn='liw', at='bool',
                    ci=True, min=0, max=1)
            try:
                mc.connectAttr(inf + '.liw', '{}.lw[{}]'.format(
                    skin_cluster, infidx[i]), f=True)
                mc.connectAttr(inf + '.obcc', '{}.ifcl[{}]'.format(
                    skin_cluster, infidx[i]), f=True)
            except Exception as e:
                pass

        # New oddity in Maya 2016 ...
        if int(maya_version) >= 2016:
            mc.skinCluster(skin_cluster, e=1, rbm=True)

        # Refresh geometry matrix
        geo = mc.skinCluster(skin_cluster, q=1, g=1)
        if geo:
            gm = mc.getAttr(geo[0] + '.wm')
            if mc.getAttr('{}.gm'.format(skin_cluster), se=1):
                mc.setAttr(skin_cluster + '.gm', *gm, type='matrix')

        print(skin_cluster + ' reset done.')

    assert all_infs, f'Expected all_infs, got: {all_infs}'
    mc.select(all_infs, r=1)
    print(mc.ls(sl=True))
    mc.dagPose(sl=True, s=1, bp=True, n='bindPose1')
