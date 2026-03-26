# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform, SkinCluster, Mesh, Shape, Joint

# Core
from smks_core.src.exceptions import MissingInfluencesError
from smks_core.src.maya.core.nodes.dg.deformers.get import (
    get_single_influenced_items)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.set.api import \
    set_skin_cluster_weights

# Core - Utils
from smks_core.src.smks_utils.files import FileExtensionError
from smks_core.src.smks_utils.logging import LOGGER, print_list, get_, SPACE

# Core - Maya
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.config import (
    MirrorTuple)

from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.data.get import (
    get_skin_influences_from_xml)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.enums import (
    SurfaceAssociation, CopySkinWeightsArg)

from smks_core.src.maya.core.nodes.dg.deformers.weights_data import (
    get_deformers_weights_data_from_json_file)

# Core - Python
from smks_core.src.smks_utils.files import (get_extension_from_file_path)


# region Public Function
def get_skin_clusters(geometry_transform) -> list[str]:
    """
    Return the skinCluster deforming given item's shape in build order:
    - item at index 0 in the list is the first skinCluster in the
    deformation pile and the lowest in the shape's history.
    - item at last index in the list is the last skinCluster in the
    deformation pile and the highest in the shape's history.

    Args:
        geometry_transform (str): Transform or shape node to get skinCluster from.

    Returns:
        list[str]: List of skinCluster names deforming given item.
    """
    node_name = str(geometry_transform)
    LOGGER.debug(f'geometry_transform: {node_name}')

    if not cmds.objExists(node_name):
        LOGGER.debug(f'Node does not exist: {node_name}')
        return []

    # 1. Determine the shape(s) and the parent transform
    shapes = []
    long_node_name = cmds.ls(node_name, long=True)[0]

    # Check if the passed node is already a shape
    if cmds.objectType(long_node_name, isAType='shape'):
        shapes = [long_node_name]
        parent_transforms = cmds.listRelatives(long_node_name, parent=True,
                                               fullPath=True) or []
        transform_name = parent_transforms[
            0] if parent_transforms else long_node_name
    else:
        # Get all non-intermediate shapes under the transform
        shapes = cmds.listRelatives(long_node_name, children=True, shapes=True,
                                    noIntermediate=True, fullPath=True) or []
        transform_name = long_node_name

    LOGGER.debug(f'shapes: {shapes}')

    if not shapes:
        return []

    skin_clusters = []
    seen_clusters = set()  # O(1) lookups for deduplication

    # 2. Extract skin clusters from history
    for shape in shapes:
        LOGGER.debug(f'Processing shape: {shape}')

        # listHistory goes upstream. The result is ordered from latest/highest
        # in history down to earliest/lowest in history.
        history = cmds.listHistory(shape, pruneDagObjects=True) or []

        # Manually filter to preserve the exact build order (cmds.ls would sort and ruin it)
        shape_skins = [n for n in history if cmds.nodeType(n) == 'skinCluster']

        # Fallback check for direct connections just in case history is broken
        connections = cmds.listConnections(shape, source=True,
                                           destination=False,
                                           type='skinCluster') or []

        # Combine maintaining order, prioritizing history
        all_shape_skins = shape_skins + [n for n in connections if
                                         n not in shape_skins]

        for sc in all_shape_skins:
            if sc in seen_clusters:
                continue

            # 3. Validate that the skinCluster actually deforms THIS geometry
            # geometry=True usually returns the transform(s) driven by the skinCluster
            deformed_geos = cmds.skinCluster(sc, query=True,
                                             geometry=True) or []
            deformed_geos_long = cmds.ls(deformed_geos, long=True) or []

            # Check if our transform (or the shape itself) is in the deformed list
            if transform_name in deformed_geos_long or shape in deformed_geos_long:
                LOGGER.debug(f'Appending {sc} to skin_clusters...')
                skin_clusters.append(sc)
                seen_clusters.add(sc)

    LOGGER.debug(f'skin_clusters (highest to lowest): {skin_clusters}')

    # 4. Reverse to get build order (lowest in history = index 0)
    skin_clusters_build_order = list(reversed(skin_clusters))
    LOGGER.debug(f'skin_clusters_build_order: {skin_clusters_build_order}')

    return skin_clusters_build_order


def get_skin_cluster(geometry_transform: str) -> str:
    skin_clusters = get_skin_clusters(geometry_transform)
    assert len(skin_clusters) == 1, ("Expected exactly 1 skinCluster, "
                                     f"got: {skin_clusters=}.")
    return skin_clusters[0]


def check_influences(source_skin_cluster: str, dest_skin_cluster: str):
    """
    TODO - Remove later
    Args:
        source_skin_cluster:
        dest_skin_cluster:

    Returns:

    """
    source_influences = cmds.skinCluster(source_skin_cluster, q=True, inf=True)
    dest_influences = cmds.skinCluster(dest_skin_cluster, q=True, inf=True)
    LOGGER.info(f'source skinCluster: {source_skin_cluster} influences:')
    for i, inf in enumerate(source_influences):
        LOGGER.info(f'{i}: {inf}')
        if inf not in dest_influences:
            LOGGER.error(f'inf: {inf} is not in {dest_skin_cluster}\'s '
                         f'influences.')


def check_weights_copy(source_geo: Transform,
                       source_skin_cluster: SkinCluster,
                       destination_geo: Transform,
                       dest_skin_cluster: SkinCluster):
    """
    Assuming that source_geo and destination_geo have the exact same shape,
    make sure that both geometries have the same skin weights for every
    vertex from source_geo and every influence of source_skin_cluster.
    Args:
        source_geo:
        source_skin_cluster:
        destination_geo:
        dest_skin_cluster:

    Raises:
        AssertionError: if any weight of any vertex for any influence is
        different between source and destination geometries.

    """
    LOGGER.info('Checking if similar shapes have same weights...')
    source_vertices = pm.ls(f'{source_geo}.vtx[*]', fl=True)
    source_influences = pm.skinCluster(source_skin_cluster, q=True,
                                         inf=True)
    for index, source_vertex in enumerate(source_vertices):
        LOGGER.info(f'{get_(1)}source_vertex: {source_vertex}')
        dest_vertex = f'{destination_geo}.vtx[{index}]'
        LOGGER.info(f'{get_(1)}dest_vertex: {dest_vertex}')
        for influence in source_influences:
            LOGGER.info(f'{get_(2)}influence: {influence}')
            kwargs = {'transform': influence, 'q': True}
            source_weight = pm.skinPercent(source_skin_cluster, source_vertex,
                                           **kwargs)
            copied_weight = pm.skinPercent(dest_skin_cluster, dest_vertex,
                                           **kwargs)
            LOGGER.info(f'{get_(3)}source_weight: {source_weight}')
            LOGGER.info(f'{get_(3)}copied_weight: {copied_weight}')
            assert source_weight == copied_weight, (
                f'Expected {source_weight}, got {copied_weight}.')


def remove_unused_influences(skin_cluster, target_influences: list):
    """
    removeUnusedInfluences from given skin_cluster.
    The MEL version runs slowly, over every influence one at a time.
    Args:
        skin_cluster:
        target_influences: target_influences (optional) allows to look for
        unused influences only in this list instead of all the skin
        cluster's influence

    Returns: list of removed influences
    """
    all_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    weighted_influences = pm.skinCluster(skin_cluster, q=True, wi=True)
    unused_influences = [
        inf for inf in all_influences if inf not in weighted_influences]
    if target_influences:
        unused_influences = [inf for inf in all_influences
                             if all([inf in target_influences,
                                    inf not in weighted_influences])]
    LOGGER.info('{}/{} influences appear to be unused.'.format(
        len(unused_influences), len(all_influences)))
    LOGGER.info('unused_influences')
    for influence in unused_influences:
        LOGGER.info('{}- {}'.format(SPACE, influence))
    pm.skinCluster(skin_cluster, e=True, removeInfluence=unused_influences)
    LOGGER.info('Removed {} unused influences.'.format(
        len(unused_influences)))
    return unused_influences


def optimize_skin_cluster_weights_export_data(skin_cluster):
    """
    Optimize skinCluster weights export data by removing all unused influences.
    Args:
        skin_cluster:

    Returns:

    """
    pre_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    pre_amount = len(pre_influences)
    LOGGER.info(f'pre_amount: {pre_amount}')
    remove_unused_influences(skin_cluster, pre_influences)
    post_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    post_amount = len(post_influences)
    LOGGER.info(f'post_amount: {post_amount}')
    delta = pre_amount - post_amount
    LOGGER.info(f'Removed {delta} unused influences.')
    return delta


def get_data_from_file(file_path):
    ext = get_extension_from_file_path(file_path)
    ext_to_getter = {'json': get_deformers_weights_data_from_json_file,
                     'xml' : get_skin_influences_from_xml}
    getter_function = ext_to_getter.get(ext)
    if getter_function is None:
        raise FileExtensionError(f'Unexpected file extension: {ext}.')

    return getter_function(file_path)


def check_influences_order(skin_cluster, influences):
    sc_influences = pm.skinCluster(skin_cluster, q=True, influences=True)
    sc_amount = len(sc_influences)
    inf_amount = len(influences)
    if not sc_amount == inf_amount:
        raise ValueError(f'Expected {inf_amount}, got {sc_amount} influences.')

    report = []
    errors = []
    for sc_inf, inf in zip(sc_influences, influences):
        if f'{sc_inf}' == f'{inf}':
            report.append(f'{sc_inf} matches {inf}')
        else:
            message = f'{sc_inf} does not match {inf}'
            report.append(message)
            errors.append(message)
    return errors, report


def connect_shape_orig_to_skin_cluster(shape_orig: Mesh,
                                       skin_cluster: SkinCluster):
    shape_orig.worldMesh.connect(skin_cluster.input[0].inputGeometry, f=True)
    shape_orig.worldMesh.connect(skin_cluster.originalGeometry[0], f=True)


def connect_skin_cluster_to_geometry(skin_cluster: SkinCluster,
                                     geometry: Transform):
    no_intermediate_shape = geometry.getShape(noIntermediate=True)
    skin_cluster.outputGeometry[0].connect(no_intermediate_shape.inMesh,
                                           force=True)


def reconnect_pre_skin_cluster(pre_skin_cluster, skin_cluster):
    LOGGER.info(f'Reconnecting pre_skin_cluster {pre_skin_cluster} before '
                f'skin_cluster {skin_cluster}...')
    output_attr = pre_skin_cluster.outputGeometry[0]
    for dest_attr in (skin_cluster.input[0].inputGeometry,
                      skin_cluster.originalGeometry[0]):
        LOGGER.info(f'Connecting {output_attr} -> {dest_attr}')
        output_attr.connect(dest_attr, f=True)


def reconnect_post_skin_cluster(skin_cluster, post_skin_cluster):
    LOGGER.info(f'Reconnecting post_skin_cluster {post_skin_cluster} after '
                f'skin_cluster {skin_cluster}...')


def restore_skin_clusters(shape_orig: Shape, skin_cluster: SkinCluster,
                          skin_clusters: list, index: int,
                          geometry: Transform):
    LOGGER.info('')
    LOGGER.info(f'Restoring skin_cluster {skin_cluster} at index {index}...')
    LOGGER.info(f'Initial skin_clusters list: {skin_clusters}')
    LOGGER.info(f'shape_orig: {shape_orig}')
    LOGGER.info(f'geometry: {geometry}')
    pre_skin_clusters = skin_clusters[:index]
    post_skin_clusters = skin_clusters[index+1:]
    LOGGER.info(f'pre_skin_clusters: {pre_skin_clusters}')
    LOGGER.info(f'post_skin_clusters: {post_skin_clusters}')

    if pre_skin_clusters:
        pre_skin_cluster = pre_skin_clusters[-1]
        reconnect_pre_skin_cluster(pre_skin_cluster, skin_cluster)

    if post_skin_clusters:
        post_skin_cluster = post_skin_clusters[0]
        reconnect_pre_skin_cluster(skin_cluster, post_skin_cluster)

    first_skin_cluster = skin_clusters[0]
    _reconnect_shape_orig(shape_orig, first_skin_cluster)

    last_skin_cluster = skin_clusters[-1]
    _reconnect_output_shape(last_skin_cluster, geometry)


def add_missing_mirror_influences(skin_cluster) -> list[str]:
    """
    Check all influences from given skin_cluster and add any missing
    influence, based on the influence name.
    Influences starting with `l_` will look for the corresponding influence
    starting with `r_` and add it automatically to the skinClusters influences.
    TODO - Add a from side feature to avoid handling left to right mirror only
    TODO - Comply with NamingConvention policy
    Returns:
        List of added influences

    """
    influences = cmds.skinCluster(skin_cluster, q=True, inf=True)
    missing_mirror_influences = []
    for inf in influences:
        if inf.startswith('l_'):
            mirror_name = f'r_{inf[2:]}'
            if mirror_name not in influences:
                missing_mirror_influences.append(mirror_name)

    LOGGER.info(f'Found {len(missing_mirror_influences)} missing influences:')
    print_list(missing_mirror_influences, 'mirror')

    added = []
    if missing_mirror_influences:
        for jnt in missing_mirror_influences:
            LOGGER.info(f'Adding: {jnt} to {skin_cluster}...')
            cmds.skinCluster(skin_cluster, e=True, addInfluence=jnt,
                             lockWeights=True, weight=0.0)
            added.append(jnt)
    return added
# endregion


# region Private Function
def get_copy_weights_kwargs(surface_association: SurfaceAssociation,
                            influence_association: tuple,
                            mirror: MirrorTuple) -> dict:
    kwargs = {
        # CopySkinWeightsArg.SOURCE_SKIN          : source_skin_cluster,
        CopySkinWeightsArg.SURFACE_ASSOCIATION  : surface_association,
        CopySkinWeightsArg.INFLUENCE_ASSOCIATION: influence_association,
        CopySkinWeightsArg.NO_MIRROR            : True}
    if mirror:
        kwargs[CopySkinWeightsArg.NO_MIRROR] = False
        if mirror.search == 'l' and mirror.replace == 'r':
            kwargs[CopySkinWeightsArg.MIRROR_INVERSE] = True
        elif mirror.search == 'r' and mirror.replace == 'l':
            kwargs[CopySkinWeightsArg.MIRROR_INVERSE] = False
        else:
            raise RuntimeError(f'Expected l, r or r, l mirror tuple, got: '
                               f'{mirror}.')
        kwargs[CopySkinWeightsArg.MIRROR_MODE] = 'YZ'
        # kwargs[
        #     CopySkinWeightsArg.DESTINATION_SKIN] = dest_skin_cluster
    # else:
    #     if not component_selection:
    #         kwargs[CopySkinWeightsArg.DESTINATION_SKIN] = dest_skin_cluster
    return kwargs


def get_destination_items(
        destination_geo: Transform,
        component_selection)\
        -> tuple[list[PyNode] | Transform, list[str] | None]:
    """

    Return the appropriate elements whether a components_selection has been
    provided or a destination_geo.
    Args:
        destination_geo: allows to copy skin_weights for the entire shape.
        component_selection: useful to copy skin weights only on a specific
        set of vertices.

    Returns:
        (components_selection, current selection list)
        or (destination_geo, None)
    """
    if component_selection:
        LOGGER.info(f'{get_(2)}Storing current selection...')
        return component_selection, cmds.ls(sl=True)
    else:
        return destination_geo, None


def check_if_all_influences_exist(influences: list[str]) -> list[Joint]:
    """

    Args:
        influences:

    Returns:

    Raises:
        MissingInfluencesError: if some influences do not exist in the scene

    """
    valid_influences = []
    missing_influences = []
    for influence in influences:
        influence_candidates = pm.ls(influence, recursive=True)
        if len(influence_candidates) == 1:
            valid_influence = influence_candidates[0]
            valid_influences.append(valid_influence)
        else:
            LOGGER.warning(f'more than one candidate has been found for '
                        f'influence: {influence}: '
                        f'({len(influence_candidates)})'
                        f' {influence_candidates}')
            missing_influences.append(influence)
    if len(valid_influences) != len(influences):
        LOGGER.error('Some influences are missing:')
        print(missing_influences)
        raise MissingInfluencesError(missing_influences)
    return valid_influences


def _reconnect_output_shape(last_skin_cluster: SkinCluster,
                            geometry: Transform):
    shape = geometry.getShape(noIntermediate=True)
    LOGGER.info(f'Connecting last_skin_cluster.outputGeometry[0] '
                f'{last_skin_cluster.outputGeometry[0]} -> shape.inMesh'
                f' {shape.inMesh}')
    last_skin_cluster.outputGeometry[0].connect(shape.inMesh, f=True)


def _reconnect_shape_orig(shape_orig: Shape, first_skin_cluster: SkinCluster):
    LOGGER.info(f'Connecting shape_orig.worldMesh[0] '
                f'{shape_orig.worldMesh[0]} -> '
                f'first_skin_cluster.input[0].inputGeometry'
                f' {first_skin_cluster.input[0].inputGeometry}')
    shape_orig.worldMesh[0].connect(first_skin_cluster.input[0].inputGeometry,
                                    f=True)
# endregion
def get_single_influence_items(items):
    """Return a list of deformed by only one skin influence items."""
    single_influenced_items = get_single_influenced_items(items)
    if not single_influenced_items:
        message = "No single_influenced_item to optimize."
        LOGGER.error(message)
        raise IndexError(message)
    LOGGER.debug("Found '{}' single_influenced_items".format(len(
        single_influenced_items)))
    return single_influenced_items


def set_skin_weights(geometry, skin_cluster, settings):
    """Not optimized."""
    for index, transform_value in settings:
        vertex = f'{geometry}.vtx[{index}]'
        cmds.skinPercent(skin_cluster, vertex, transformValue=transform_value)


def set_curve_skin_weights_by_index(nurbs_curve: str, joints: list[str]):
    """Optimized."""
    skin_clusters = get_skin_clusters(nurbs_curve)
    assert len(skin_clusters) == 1, ("More than one skinCluster is not yet "
                                     "supported.")
    skin_cluster = skin_clusters[0]
    weights_dict = {}
    for i, joint in enumerate(joints):
        weights_dict[i] = {i: 1.0}

    set_skin_cluster_weights(nurbs_curve, skin_cluster, joints, weights_dict)
