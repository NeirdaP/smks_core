from maya import cmds
import pymel.core as pm

from smks_core.maya.deformers.skin_clusters.enums import (SurfaceAssociation,
                                                          InfluenceAssociation)
from smks_core.maya.deformers.skin_clusters.set.pymel import (
    update_dest_skin_cluster)
from smks_core.tests.pytests.maya_tests._maya_fixtures import maya_scene
from smks_core.maya.deformers.skin_clusters.get.pymel import (
    get_skin_cluster, get_skin_cluster_config_dict)
from smks_core.maya.deformers.skin_clusters.tools import (
    import_skin_weights_from_file, copy_skin)
from smks_core.tests.pytests.maya_tests.skinning_tests._fixtures import (
    test_cube, destination_test_cube, test_joints, set_skin_weights)


def test_export_import_skin_weights(maya_scene, test_cube, test_joints):
    from smks_core.maya.deformers.skin_clusters.tools import (
        export_skin_weights_to_file)

    center, lower, higher = test_joints

    skin_cluster = cmds.skinCluster(center, lower, higher, test_cube)[0]

    settings = ([0, (center, 1.0)], [1, (center, 1.0)], [2, (center, 1.0)],
                [3, (higher, 1.0)], [4, (center, 1.0)], [5, (center, 1.0)],
                [6, (lower, 1.0)], [7, (center, 1.0)])
    set_skin_weights(test_cube, skin_cluster, settings)

    test_cube = pm.PyNode(test_cube)
    path = r'C:\Users\simon.reynaud\Documents\tmp\skin_weights.json'
    export_skin_weights_to_file(test_cube, path)
    cmds.delete(skin_cluster)
    import_skin_weights_from_file(test_cube, path)
    skin_cluster = get_skin_cluster(test_cube)

    for index, (joint, weight) in settings:
        vertex =  f'{test_cube}.vtx[{index}]'
        restored_weight = cmds.skinPercent(str(skin_cluster), vertex, q=True,
                                           transform=joint)
        assert restored_weight == weight, (f'Expected weight: {weight}, '
                                           f'got: {restored_weight}.')


def test_copy_skin(maya_scene, test_cube, destination_test_cube, test_joints):
    center, lower, higher = test_joints

    source_skin_cluster = cmds.skinCluster(center, lower, higher, test_cube)[0]
    dest_skin_cluster = cmds.skinCluster(center, destination_test_cube)[0]

    settings = ([0, (center, 1.0)], [1, (center, 1.0)], [2, (center, 1.0)],
                [3, (higher, 1.0)], [4, (center, 1.0)], [5, (center, 1.0)],
                [6, (lower, 1.0)], [7, (center, 1.0)])
    set_skin_weights(test_cube, source_skin_cluster, settings)

    # check source skinCluster
    for index, (joint, weight) in settings:
        vertex =  f'{test_cube}.vtx[{index}]'
        set_weight = pm.skinPercent(source_skin_cluster, vertex, q=True,
                                       transform=joint)
        print(f'weight: {vertex} ({joint}: {weight}) has been successfully '
              f'set')
        assert set_weight == weight, (f'Expected weight: {weight}, got: '
                                      f'{set_weight}.')

    print('')
    for index, vertex in enumerate(cmds.ls(f'{destination_test_cube}.vtx[*]',
                                           fl=True)):
        vertex =  f'{destination_test_cube}.vtx[{index}]'
        set_weight = pm.skinPercent(dest_skin_cluster, vertex, q=True,
                                    transform=center)
        print(f'weight: {vertex} ({center}: {set_weight})')

    source_skin_cluster = pm.PyNode(source_skin_cluster)
    dest_skin_cluster = pm.PyNode(dest_skin_cluster)
    surface_association = SurfaceAssociation.CLOSEST_POINT
    influence_association = (InfluenceAssociation.LABEL,
                             InfluenceAssociation.ONE_TO_ONE)

    config_dict = get_skin_cluster_config_dict(source_skin_cluster,
                                               mirror=None)
    update_dest_skin_cluster(dest_skin_cluster, config_dict)

    copy_skin(test_cube, destination_test_cube, mirror=None,
              surface_association=surface_association,
              influence_association=influence_association)

    for index, (joint, weight) in settings:
        vertex =  f'{destination_test_cube}.vtx[{index}]'
        copied_weight = pm.skinPercent(dest_skin_cluster, vertex, q=True,
                                       transform=joint)
        print(f'weight: {vertex} ({joint}: {weight}) has been successfully '
              f'copied')
        assert copied_weight == weight, (f'Expected weight: {weight}, got: '
                                         f'{copied_weight}.')
