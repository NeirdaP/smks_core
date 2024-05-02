import pymel.core as pm
from smks_core.tests.maya_tests._maya_fixtures import maya_scene


def test_create_skin_cluster(maya_scene):
    from smks_core.maya.deformers.skin_clusters.tools import export_skin
    from smks_core.maya.rigging import restore_skin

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

    skin_cluster = pm.skinCluster(joints, transform)

    def set_skin_weights(settings):
        for index, transform_value in settings:
            vertex =  f'{transform}.vtx[{index}]'
            pm.skinPercent(skin_cluster, vertex, transformValue=transform_value)

    set_skin_weights(([0, (center, 1.0)],
                      [1, (center, 1.0)],
                      [2, (center, 1.0)],
                      [3, (higher, 1.0)],
                      [4, (center, 1.0)],
                      [5, (center, 1.0)],
                      [6, (lower, 1.0)],
                      [7, (center, 1.0)]))

    path = r'C:\Users\simon.reynaud\Documents\tmp\skin_weights.xml'
    export_skin(transform, path)
    pm.delete(skin_cluster)
    skin_cluster = restore_skin(transform, path)

    for index, (joint, weight) in settings:
        vertex =  f'{transform}.vtx[{index}]'
        restored_weight = pm.skinPercent(skin_cluster, vertex, q=True,
                                         transform=joint)
        assert restored_weight == weight, (f'Expected weight: {weight}, '
                                           f'got: {restored_weight}.')
