from maya import cmds

from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import (
    set_curve_skin_weights_by_index, get_skin_clusters, get_skin_cluster)


def test_get_skin_clusters():
    points = [(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)]
    curve = cmds.curve(p=points)
    cmds.select(cl=True)
    joints = [cmds.joint(p=point) for point in points]
    cmds.select(clear=True)
    expected_skin_clusters = []
    for i, joint in enumerate(joints):
        skin_cluster_result = cmds.skinCluster(joint, curve, tsb=True,
                                               name=f"test_skin_cluster{i}",
                                               removeUnusedInfluence=False,
                                               multi=True)

        expected_skin_clusters.extend(skin_cluster_result)

    actual_skin_clusters = get_skin_clusters(curve)
    assert len(actual_skin_clusters) == len(expected_skin_clusters)
    assert actual_skin_clusters == expected_skin_clusters
    assert isinstance(actual_skin_clusters, list)
    for skin_cluster in actual_skin_clusters:
        assert cmds.objExists(skin_cluster)
        assert cmds.objectType(skin_cluster) == "skinCluster"


def test_get_skin_cluster():
    points = [(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)]
    curve = cmds.curve(p=points)
    cmds.select(cl=True)
    joints = [cmds.joint(p=point) for point in points]
    skin_cluster_result = cmds.skinCluster(joints, curve, tsb=True,
                                    name="test_skin_cluster",
                                    removeUnusedInfluence=False)
    expected_skin_cluster = skin_cluster_result[0]

    actual_skin_cluster = get_skin_cluster(curve)
    assert actual_skin_cluster == expected_skin_cluster
    assert isinstance(actual_skin_cluster, str)
    assert cmds.objExists(actual_skin_cluster)
    assert cmds.objectType(actual_skin_cluster) == "skinCluster"


def test_set_curve_skin_weights_by_index():
    points = [(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)]
    curve = cmds.curve(p=points)
    cmds.select(cl=True)
    joints = [cmds.joint(p=point) for point in points]
    skin_cluster_result = cmds.skinCluster(joints, curve, tsb=True,
                                           name="test_skin_cluster",
                                           removeUnusedInfluence=False,
                                           obeyMaxInfluences=True,
                                           maximumInfluences=1)
    skin_cluster = skin_cluster_result[0]

    # first check
    for i, cv in enumerate(cmds.ls(f"{curve}.cv[*]", flatten=True)):
        joint = joints[i]
        value = cmds.skinPercent(skin_cluster, cv, transform=joints[i],
                                 query=True)
        print(f"{cv}'s weight for {joint}: {value} (expected weight 1.0)")

    set_curve_skin_weights_by_index(curve, joints)

    # second check
    for i, cv in enumerate(cmds.ls(f"{curve}.cv[*]", flatten=True)):
        value = cmds.skinPercent(skin_cluster, cv, transform=joints[i],
                                 query=True)
        assert value == 1.0
