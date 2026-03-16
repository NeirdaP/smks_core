from maya import mel, cmds

from smks_core.src.smks_utils.logging import LOGGER


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    cmds.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(cmds.ls(sl=True)))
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

    maya_version = cmds.about(v=1)

    all_infs = []
    for skin_cluster in skin_clusters_list:
        infs = cmds.skinCluster(skin_cluster, q=1, inf=1)
        assert infs, f'Expected infs, got: {infs}'
        all_infs += infs

        dagpose = cmds.listConnections(infs, t='dagPose')
        if dagpose:
            cmds.delete(dagpose)

        # Get number of used influence from last matrix attribute index
        macount = int(
            cmds.listAttr(skin_cluster + '.ma', m=1)[-1].split('[')[1][:-1]) + 1

        # Get ordered list of influences including disconnected matrix input
        ma = [a[0] for a in (
            cmds.listConnections(skin_cluster + '.ma[{0}]'.format(i), s=1, d=0) or ['']
            for i in range(macount))]
        infidx = [ma.index(i) for i in infs]

        for i, inf in enumerate(infs):
            wim = cmds.getAttr(inf + '.wim')
            if cmds.getAttr('{}.pm[{}]'.format(skin_cluster, infidx[i]), se=1):
                cmds.setAttr(
                    '{}.pm[{}]'.format(skin_cluster, infidx[i]), typ='matrix', *wim)
            if not cmds.objExists(inf + '.liw'):
                cmds.addAttr(
                    inf, ln='lockInfluenceWeights', sn='liw', at='bool',
                    ci=True, min=0, max=1)
            try:
                cmds.connectAttr(inf + '.liw', '{}.lw[{}]'.format(
                    skin_cluster, infidx[i]), f=True)
                cmds.connectAttr(inf + '.obcc', '{}.ifcl[{}]'.format(
                    skin_cluster, infidx[i]), f=True)
            except Exception as e:
                pass

        # New oddity in Maya 2016 ...
        if int(maya_version) >= 2016:
            cmds.skinCluster(skin_cluster, e=1, rbm=True)

        # Refresh geometry matrix
        geo = cmds.skinCluster(skin_cluster, q=1, g=1)
        if geo:
            gm = cmds.getAttr(geo[0] + '.wm')
            if cmds.getAttr('{}.gm'.format(skin_cluster), se=1):
                cmds.setAttr(skin_cluster + '.gm', *gm, type='matrix')

        print(skin_cluster + ' reset done.')

    assert all_infs, f'Expected all_infs, got: {all_infs}'
    cmds.select(all_infs, r=1)
    print(cmds.ls(sl=True))
    cmds.dagPose(sl=True, s=1, bp=True, n='bindPose1')
