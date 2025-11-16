# Standard Libraries
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core.nodetypes import Transform, SkinCluster, Mesh

from smks_core.src.exceptions import (MissingInfluencesError, NoShapeError,
                                      NoIntermediateShapeError,
                                      TooManyShapesError)

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, print_list
from smks_core.src.smks_utils.python import (measure_elapsed_time, check_type,
                                             print_dict,
                                             check_list_items_order,
                                             get_list_as_string)

# Core - Maya
from smks_core.src.maya.enums import MayaArgs
from smks_core.src.maya.maya_exceptions import InfluenceOrderError
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    get_names_set, Influences)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SkinClusterArg)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.cmds import (
    get_skin_clusters_from_selection)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)
from smks_core.src.maya.nodes.naming.utils import get_index_dict


@measure_elapsed_time
def get_skin_cluster_weights_pymel(geo_transform, skin_cluster):
    """
    DEPRECATED - Please use the:
    deformers.skin_clusters.get.api.get_skin_cluster_weights_pymel
    function instead.
    Args:
        geo_transform:
        skin_cluster:

    Returns:

    """
    vertices = pm.ls(f'{geo_transform}.vtx[*]', fl=True)
    assert vertices, (f'Expected a mesh with vertices, got: {geo_transform} '
                      f'with {len(vertices)} vertices.')
    influences = pm.skinPercent(skin_cluster, vertices[0], transform=None,
                                query=True)
    skin_cluster_weights = []
    for v, vertex in enumerate(vertices):
        weights = pm.skinPercent(skin_cluster, vertex, query=True, value=True)
        # transform_value = influence, value
        skin_cluster_weights.append(weights)

    return skin_cluster_weights


def is_skin_cluster(deformer):
    return isinstance(deformer, pm.nt.SkinCluster)


def get_skin_influences(skin_cluster):
    """
    :param skin_cluster: skinCluster node
    :return: influences that deform given item through a skinCluster node
    :rtype: list
    """
    return pm.skinCluster(skin_cluster, q=True, inf=True)


def get_skin_cluster_config_dict(source_skin_cluster: SkinCluster,
                                 mirror: MirrorTuple=None) -> dict:
    check_type(source_skin_cluster, SkinCluster, 'source_skin_cluster')
    if mirror:
        check_type(mirror, MirrorTuple, 'MirrorTuple')
    config_dict = {}
    parameters = (SkinClusterArg.INFLUENCE,
                  SkinClusterArg.OBEY_MAX_INFLUENCES,
                  SkinClusterArg.MAXIMUM_INFLUENCES)
    for key in parameters:
        LOGGER.debug(f"Getting the {key} parameter from source_skinCluster...")
        kwargs = {MayaArgs.QUERY: True, key: True}
        config_dict[key] = pm.skinCluster(source_skin_cluster, **kwargs)

    LOGGER.debug(f"source_dict ({len(config_dict)}): ")
    # pprint.pprint(config_dict)

    source_influences = config_dict.pop(SkinClusterArg.INFLUENCE)
    if mirror:
        source_influences = get_mirror_influences(source_influences, mirror)
    config_dict[SkinClusterArg.INFLUENCE] = source_influences

    return config_dict


def _get_mirror_influence(influence: Transform,
                          mirror: MirrorTuple) -> Transform:
    """
    Look for a mirror influence using the search and replace attributes of
    the mirror namedTuple.
    Args:
        influence: influence to look a mirror influence for.
        mirror: namedTuple with search and replace attributes.

    Returns:
        mirror_influence if any exists, or influence.

    """
    influence_parts = influence.split('_')
    for p, part in enumerate(influence_parts):
        if part == mirror.search:
            influence_parts[p] = part.replace(mirror.search, mirror.replace)
    mirror_influence = '_'.join(influence_parts)

    if not pm.objExists(mirror_influence):
        LOGGER.debug(f'Unable to find a mirror influence from: {influence} '
                     f'with search and replace settings: {mirror.search}, '
                     f'{mirror.replace}.')
        return influence
    return pm.PyNode(mirror_influence)


def get_mirror_influences(source_influences: list,
                          mirror: MirrorTuple) -> list:
    """
    Args:
        source_influences:
        mirror: search and replace namedTuple

    Returns:
        list of influences similar to source_influences with replaced
        mirror_influences when any exists.
    """
    return [_get_mirror_influence(_, mirror) for _ in source_influences]


def check_skin_clusters_order(skinned_geometry: Transform,
                              skin_clusters_pre: list):
    """
    Check that both lists of skinClusters have the same size, elements and
    items order.
    Args:
        skinned_geometry: item skinned by one or more skinClusters.
        skin_clusters_pre: stored list of skinClusters.


    Raises:
        AssertionError: if both lists do not have the same size, or if all
        items are not similar in both lists.

    """
    print_list(skin_clusters_pre, 'skin_clusters_pre')
    # pre_amount = len(skin_clusters_pre)

    # skin_clusters_post = get_skin_clusters(skinned_geometry)
    # print_list(skin_clusters_post, 'skin_clusters_post')
    # post_amount = len(skin_clusters_post)
    # assert pre_amount == post_amount, (
    #     f'Expected same amount of skinCluster, got: {pre_amount}, '
    #     f'{post_amount}')
    # for i, (before, after) in enumerate(zip(skin_clusters_pre,
    #                                         skin_clusters_post)):
    #     # assert before == after, (f'Expected {before} at skinCluster order '
    #     #                          f'index: {i}, got: {after}.')
    #     LOGGER.info(f'{i}: {before} -> {after}')


def get_max_influences(skin_cluster: SkinCluster) -> int:
    return pm.skinCluster(skin_cluster, query=True, maximumInfluences=True)


def check_skin_cluster_influences(skin_cluster: SkinCluster,
                                  pre_influences: list):
    """

    Args:
        skin_cluster:
        pre_influences:

    Returns:
        MissingInfluencesError: if pre_influences and post_influences are not
        the same.
    """
    pm.select(clear=True)
    post_influences = pm.skinCluster(skin_cluster, q=True, inf=True)

    pre_influences_set = get_names_set(pre_influences)
    post_influences_set = get_names_set(post_influences)
    missing_influences = pre_influences_set - post_influences_set  # difference
    if missing_influences:
        raise MissingInfluencesError(missing_influences)


def can_be_deformed(item) -> bool:
    """
    Verify that given item has valid shapes to be deformed.
    Args:
        item: item to be checked.

    Returns:
        True if all requirements are met.

    Raises:
        NoShapeError: if item does not have any shape.
        NoIntermediateShapeError: if item does not have any noIntermediate
        shape.
    """
    shapes = pm.listRelatives(item, s=True)
    if not shapes:
        raise NoShapeError(f'Expected at least one shape for {item}, got: '
                           f'{shapes}.')

    no_intermediate_shapes = pm.listRelatives(item, s=True, ni=True)
    if not no_intermediate_shapes:
        raise NoIntermediateShapeError(f'Expected no intermediate shapes for '
                                       f'{item}, got: '
                                       f'{no_intermediate_shapes}.')

    amount = len(no_intermediate_shapes)
    if amount > 1:
        for shape in no_intermediate_shapes:
            # prevent copy skin from running on multiple Mesh shapes
            if isinstance(shape, Mesh):
                raise TooManyShapesError(f'Expected exactly 1 intermediate '
                                         f'shape for {item}, got: {amount} '
                                         f'({no_intermediate_shapes}).')
    return True


def get_valid_influences(influences,
                         ignore_missing: bool=False) -> Influences:
    """

    Args:
        influences:
        ignore_missing:

    Returns:

    """
    valid = []
    ignored = []
    missing = []
    for influence in influences:
        influence_candidates = pm.ls(influence, recursive=True)
        if len(influence_candidates) == 1:
            valid_influence = influence_candidates[0]
            valid.append(valid_influence)
        elif influence in influence_candidates:
            for candidate in influence_candidates:
                if candidate.name() == str(influence):
                    valid.append(candidate)
        else:
            message = (f'Expected a valid influence from: {influence}, '
                       f'got: {influence_candidates}.')
            if ignore_missing:
                LOGGER.warning(message)
                ignored.append(influence)
            else:
                LOGGER.error(message)
                missing.append(influence)
    if missing:
        raise MissingInfluencesError(missing)

    errors, report = check_list_items_order(valid, influences)
    if errors:
        reorder_dict = get_index_dict(valid, influences)
        raise InfluenceOrderError(get_list_as_string(errors))

    return Influences(valid, missing, ignored)


def reset_skin_cluster_from_selection():
    sel = pm.ls(sl=True)

    # transforms = pm.ls(sl=True, type='transform')
    # for transform in transforms:
    #     skin_clusters_list = get_skin_clusters(transform)
    #     LOGGER.info(f'skin_clusters_list (pymel): {skin_clusters_list}')
    #
    #     skin_clusters_list = [_.name() for _ in skin_clusters_list]  # get str
    #     LOGGER.info(f'skin_clusters_list (str): {skin_clusters_list}')

    skin_clusters_list = get_skin_clusters_from_selection()
    reset_skin_cluster(skin_clusters_list)

    pm.select(sel, replace=True)  # restore selection


def get_shape_orig(skin_cluster: SkinCluster, recursive: bool=True) -> Mesh:
    """

    Args:
        skin_cluster:
        recursive: to walk through all skinCluster until finding a mesh shape.

    Returns:
        shape

    """
    kwargs = {'source': True, 'd': False, 'p': True}
    # input_geometry_attr = pm.listConnections(
    #         skin_cluster.input[0].inputGeometry, **kwargs)[0]
    original_geometry_attr = pm.listConnections(
            skin_cluster.originalGeometry[0], **kwargs)[0]

    # input_geometry = input_geometry_attr.node()
    original_geometry = original_geometry_attr.node()

    # assert input_geometry == original_geometry, (
    #     'Expected the same geometry in both input and original geometry '
    #     f'attributes, got:\ninput_geometry: '
    #     f'{input_geometry}\noriginal_geometry: {original_geometry}')

    if isinstance(original_geometry, SkinCluster) and recursive == True:
        return get_shape_orig(original_geometry)
    elif isinstance(original_geometry, Mesh):
        return original_geometry
    else:
        raise ConnectionError(f'Expected a skinCluster or a mesh, got: '
                              f'{original_geometry} of type: '
                              f'{type(original_geometry)}')


def get_skin_cluster_name(item: Any, extra_part: str = '') -> str:
    """

    Args:
        item: either a str or a Pymel Transform instance.
        extra_part: optional extra_part.

    Returns:
        new_skin_cluster name

    """
    base_name = item if isinstance(item, str) else item.nodeName()
    skin_cluster_name = f'{base_name}{extra_part}_skinCluster'
    if cmds.objExists(skin_cluster_name):
        raise NameError(f'A node named {skin_cluster_name} already exists.')
    return skin_cluster_name


def check_influences_order(skin_cluster, influences):
    sc_influences = pm.skinCluster(skin_cluster, q=True, influence=True)
    sc_influences_str = [f'_' for _ in sc_influences]
    influences_str = [f'_' for _ in influences]
    return check_list_items_order(sc_influences_str, influences_str)


def get_serialized_skin_influences(skin_cluster):
    """
    Return a serialized (string names only), list of influences from given
    skinCluster for json export purposes.
    Args:
        skin_cluster str, pm.nt.SkinCluster: skinCluster node.

    Returns (list): list of influences names.

    """
    influence_names = [_.name() for _ in get_skin_influences(skin_cluster)]
    # influence_names.sort()  # messing around with weights order
    return influence_names


def _update_max_influence(skin_cluster: SkinCluster,
                          target_max_influences: list):
    """
    Update skin_cluster's max influences if needed.
    Args:
        skin_cluster:
        target_max_influences:

    Returns:

    """
    max_influences = get_max_influences(skin_cluster)
    if target_max_influences > max_influences:
        _set_max_influences(skin_cluster, target_max_influences)


def _update_max_influences_from_config_dict(skin_cluster: SkinCluster,
                                            config_dict: dict):
    """
    Get the obeyMaxInfluences and maximumInfluences from config dict,
    and update skin_cluster accordingly.
    Args:
        skin_cluster:
        config_dict:
    """
    obey_max_influences = config_dict.get(
            SkinClusterArg.OBEY_MAX_INFLUENCES, False)
    if obey_max_influences:
        target_max_influences = config_dict.get(
                SkinClusterArg.MAXIMUM_INFLUENCES, 0)
        _update_max_influence(skin_cluster, target_max_influences)


def _add_missing_influences(skin_cluster, required_influences):
    current_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    if not required_influences:
        raise ValueError(f'Expected required_influences, got: '
                         f'{required_influences}')
    for required_influence in required_influences:
        if required_influence not in current_influences:
            pm.skinCluster(skin_cluster, edit=True, lockWeights=True,
                           weight=0, addInfluence=required_influence)


def update_dest_skin_cluster(skin_cluster, config_dict):
    """
    Add missing influences from config_dict to given skin_cluster and update
    maxInfluence attribute.
    Args:
        skin_cluster:
        config_dict:

    Returns:

    """
    print_dict(config_dict, 'config_dict')
    _add_missing_influences(skin_cluster,
                            config_dict[SkinClusterArg.INFLUENCE])
    _update_max_influences_from_config_dict(skin_cluster, config_dict)


def normalize_weights(geo, skin_cluster):
    """
    Normalize skin weights on given geometry and skinCluster
    """
    current_selection = pm.ls(sl=True)
    pm.select(geo, replace=True)
    LOGGER.info(
        'normalizing weights on geo: \'{}\' (skinCluster: \'{}\')'.format(
            geo, skin_cluster))
    try:
        pm.skinPercent(skin_cluster, normalize=True)
    except RuntimeError as e:
        LOGGER.warning(str(e))
    finally:
        pm.select(current_selection, r=True)


def _set_max_influences(skin_cluster: SkinCluster, max_influences):
    LOGGER.debug(f"Setting {skin_cluster} max influences to: {max_influences}")
    pm.skinCluster(skin_cluster, edit=True,
                   maximumInfluences=max_influences)


def set_skin_weights_on_curve_by_distance(nurbs_curve, joint_list,
                                          max_influences=2):
    # Iterate over each point on the curve
    for i in range(nurbs_curve.numCVs()):
        # Get the world space position of the current point
        cv_position = pm.pointPosition(nurbs_curve.cv[i], world=True)

        # Calculate distances to each joint
        distances = [(joint, (cv_position - joint.getTranslation(
            space='world')).length()) for joint in joint_list]

        # Sort distances and get the closest joints (up to max_influences)
        sorted_distances = sorted(distances, key=lambda x: x[1])[
                           :max_influences]

        # Normalize distances to create weight values
        total_distance = sum(distance[1] for distance in sorted_distances)
        weights = [(joint, 1.0 - distance / total_distance) for
                   joint, distance in sorted_distances]

        # Set skin weights for the current point on the curve
        # [('joint1', 0.2), ('joint3', 0.8)]
        print(f'weights: {weights}')
        pm.skinPercent('skinCluster1', nurbs_curve.cv[i],
                       transformValue=weights)


def add_influences_to_skin_cluster(skin_cluster: SkinCluster,
                                   influences: list[Transform]):
    LOGGER.info(f'Adding missing influences to skinCluster: {skin_cluster}...')
    for influence in influences:
        pm.skinCluster(skin_cluster, edit=True, addInfluence=influence,
                       dropoffRate=4, lockWeights=True, weight=0)
        pm.skinCluster(skin_cluster, edit=True, influence=influence,
                       lockWeights=False)


def set_unique_skin_cluster_weights(basename, skin_cluster, ext, method, remap,
                                    directory_path):
    """
    Sets the skin cluster weights using deformersWeights command.
    WARNING: Only supports a single skinClusters deforming a geometry.
    Args:
        basename:
        skin_cluster:
        ext:
        method:
        remap:
        directory_path:

    Returns:

    """
    return pm.deformerWeights(basename, im=True, deformer=skin_cluster,
                              format=ext.upper(), method=method,
                              remap=remap, path=directory_path)


