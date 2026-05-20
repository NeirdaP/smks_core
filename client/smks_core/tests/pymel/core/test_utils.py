# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
from pymel import core as pm
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.enums import (
    SurfaceAssociation, InfluenceAssociation)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import (
    set_skin_weights, get_skin_cluster)

# ─────────────────────────────────────────────────────────────
# Core - Maya
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.pymel.core.nodes.dg.skin_clusters import (
    get_skin_cluster_config_dict, update_dest_skin_cluster)

# ─────────────────────────────────────────────────────────────
# Core - Pymel
from smks_core.src.pymel.core.utils import (create_guide,
                                            export_skin_weights_to_file,
                                            import_skin_weights_from_file,
                                            copy_skin)

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.conftest import maya_test_scene


def test_create_guide(maya_test_scene):
    expected_name = 'position_guide'
    dag_node = create_guide(expected_name)
    assert str(dag_node.transform) == expected_name


def test_create_guide_dry_creates_expected_names(maya_test_scene):
    name = DEFAULT_NAMING_CONVENTION.compute_name(
            "position", item_type=RigDagType.GUIDE)
    built_guide_dag_node = create_guide(name, rig_dag_type=RigDagType.GUIDE,
                                   dry=True)
    assert built_guide_dag_node.transform == "position_guide"
    assert "position_guide_xShape" in built_guide_dag_node.shapes
    assert "position_guide_yShape" in built_guide_dag_node.shapes
    assert "position_guide_zShape" in built_guide_dag_node.shapes


def test_create_guide_dry_does_not_create_guide(maya_test_scene):
    guide_dry_names = create_guide('position', dry=True)
    assert not cmds.ls(guide_dry_names.all_names)


def test_export_import_skin_weights(maya_test_scene, test_cube, test_joints):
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


def test_copy_skin(maya_test_scene, test_cube, destination_test_cube, test_joints):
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
