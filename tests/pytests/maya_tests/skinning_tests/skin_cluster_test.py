import pymel.core as pm

from smks_core.maya.deformers.skin_clusters.get.pymel import get_skin_cluster
from smks_core.maya.deformers.skin_clusters.tools import (
    import_skin_weights_from_file)
from .._maya_fixtures import maya_scene


def test_create_skin_cluster(maya_scene):
    from smks_core.maya.deformers.skin_clusters.tools import export_skin_weights_to_file

    transform, node = pm.polyCube()
    print(f'transform: {transform}')
    print(f'node: {node}')

    def create_joints(settings):
        jnts = []
        for point, name in settings:
            pm.select(clear=True)
            jnts.append(pm.joint(p=point, n=name))
        return jnts

    settings = (((0, 0, 0), 'center'),
                ((-.5, -.5, -.5), 'lower'),
                ((.5, .5, .5), 'higher'))
    center, lower, higher = create_joints(settings)

    skin_cluster = pm.skinCluster(center, lower, higher, transform)

    def set_skin_weights(settings):
        for index, transform_value in settings:
            vertex =  f'{transform}.vtx[{index}]'
            pm.skinPercent(skin_cluster, vertex, transformValue=transform_value)

    settings = ([0, (center, 1.0)],
                [1, (center, 1.0)],
                [2, (center, 1.0)],
                [3, (higher, 1.0)],
                [4, (center, 1.0)],
                [5, (center, 1.0)],
                [6, (lower, 1.0)],
                [7, (center, 1.0)])
    set_skin_weights(settings)

    path = r'C:\Users\simon.reynaud\Documents\tmp\skin_weights.json'
    export_skin_weights_to_file(transform, path)
    pm.delete(skin_cluster)
    import_skin_weights_from_file(transform, path)
    skin_cluster = get_skin_cluster(transform)

    for index, (joint, weight) in settings:
        vertex =  f'{transform}.vtx[{index}]'
        restored_weight = pm.skinPercent(skin_cluster, vertex, q=True,
                                         transform=joint)
        assert restored_weight == weight, (f'Expected weight: {weight}, '
                                           f'got: {restored_weight}.')
