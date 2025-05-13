import os
from pathlib import Path
from typing import List

from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform, SkinCluster, Mesh, Shape, Joint

from smks_core.src.exceptions import (HistoryError, MissingInfluencesError,
                                      DeprecatedDeformerDataError,
                                      NoSkinClusterError, NoSkinWeightsData)
from smks_core.src.file.exceptions import FileExtensionError
from smks_core.src.linguistics.english.tools import print_list

from smks_core.src.logging import LOGGER, SPACE, get_

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.deformers.get import get_deformers_weights
from smks_core.src.maya.nodes.deformers.skin_clusters.config import MirrorTuple
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster, check_skin_cluster_influences,
    create_extra_skin_cluster, _get_skin_cluster_name)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    CopySkinWeightsArg, SurfaceAssociation, InfluenceAssociation)

from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_clusters)
from smks_core.src.maya.nodes.deformers.skin_clusters.data.get import (
    get_skin_influences_from_xml)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster, get_existing_skin_cluster, get_skin_cluster_config_dict)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.api import (
    set_skin_cluster_weights)
from smks_core.src.maya.nodes.deformers.skin_clusters.set.cmds import (
    reset_skin_cluster)
from smks_core.src.maya.nodes.deformers.skin_clusters.get.cmds import (
    get_skin_clusters_from_selection)

from smks_core.src.maya.nodes.deformers.skin_clusters.set.pymel import (
    add_influences_to_skin_cluster, normalize_weights)

from smks_core.src.maya.nodes.deformers.weights_data import (
    get_deformers_weights_data_from_json_file, DeformerData,
    DeformerWeightsData)

from smks_core.src.maya.files.file_paths import get_maya_path
from smks_core.src.maya.selection.pymel import get_related_transform

from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_atomic_components

from smks_core.src.pipe.directories import get_asset_data_directory
from smks_core.src.pipe.file_paths import (get_task_skin_file_path,
                                           SKIN_DATA_EXT)
from smks_core.src.pipe.utils import get_task_type
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.file_paths import prepare_directory
from smks_core.src.python.json_tools import write_json_file


def _import_skin_weights_from_xml_file(item, file_path, ignore_missing=False):
    """
    Function that imports skin data from a xml file onto given item.
    WARNING: Only supports a single skinCluster. For several skin clusters,
    please use the _import_skin_weights_from_json_file function.
    """
    skin_cluster = get_skin_cluster(item)
    skin_influences = get_skin_influences_from_xml(file_path)
    if not skin_cluster:
        skin_cluster = create_skin_cluster(item, skin_influences,
                                           ignore_missing=ignore_missing)
    result = import_skin(item, file_path)
    normalize_weights(item, skin_cluster)
    return result


def _get_copy_weights_kwargs(surface_association: SurfaceAssociation,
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


def _get_destination_items(destination_geo, component_selection):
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


@undoable
def copy_skin(
        source_geo: Transform,
        destination_geo: Transform,
        component_selection: list=None,
        mirror: MirrorTuple=None,
        surface_association: SurfaceAssociation=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple=(InfluenceAssociation.LABEL,
                                      InfluenceAssociation.ONE_TO_ONE)):
    """
    Copy Skin from source geometry to destination geometry.
    Args:
        source_geo: Source geometry.
        destination_geo: Destination Geometry.
        component_selection: optional destination geometry components to
        copy skin weights onto.
        mirror: Tuple or List of (search, replace) strings
        surface_association: The surfaceAssociation flag controls how the
        weights are transferred between the surfaces: "closestPoint",
        "rayCast", or "closestComponent". The default is closestComponent.
        influence_association: The influenceAssociation flag controls how
        the influences on the source and target skins are matched up. The
        flag can be included multiple times to specify multiple association
        schemes that will be invoked one after the other until all
        influences have been matched up. Supported values are
        "closestJoint", "closestBone", "label", "name", "oneToOne". The
        default is closestJoint.
    """
    if not source_geo:
        raise ValueError(f'Expected a source_geo, got: {source_geo}')

    if not destination_geo:
        raise ValueError(f'Expected a destination_geo, got: {destination_geo}')
    LOGGER.info('Copying skin weights')
    LOGGER.info(f'{get_(1)}From: {source_geo}')
    LOGGER.info(f'{get_(1)}To: {destination_geo}')
    LOGGER.info(f'{get_(1)}component_selection: {component_selection}')

    destination_items, stored_selection = _get_destination_items(
            destination_geo, component_selection)

    kwargs = _get_copy_weights_kwargs(surface_association,
                                      influence_association, mirror)
    LOGGER.info(f'Selecting source_geo: {source_geo}')
    LOGGER.info(f'destination_items: {destination_items}')
    pm.select(source_geo, destination_items, replace=True)
    LOGGER.info(f'kwargs: {kwargs}')
    selection = cmds.ls(sl=True)
    LOGGER.info(f'cmds.copySkinWeights(\'{selection}\', **{kwargs})')

    source_skin_cluster = get_skin_cluster(source_geo)
    destination_skin_cluster = get_skin_cluster(destination_geo)
    LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
    LOGGER.info(f'destination_skin_cluster: {destination_skin_cluster}')

    if destination_skin_cluster is None:
        destination_skin_cluster = create_destination_skin_cluster_from_source(
                source_skin_cluster, destination_geo)
    cmds.copySkinWeights(ss=f'{source_skin_cluster}',
                         ds=f'{destination_skin_cluster}',
                         **kwargs)

    if stored_selection:
        LOGGER.info(f'{get_(2)}Re-selecting stored selection...')
        cmds.select(stored_selection, replace=True)


def get_geometries_from_items(items: list) -> dict:
    """

    Args:
        items:

    Returns:
        A dict of geometries associated with their corresponding components.

    """
    LOGGER.info('Getting geometries from items:')
    print_list(items, 'items')
    destination_components = get_atomic_components(items)

    destination_geos = {}
    # LOGGER.info('destination_components:')
    for component in destination_components:
        # LOGGER.info(f'{SPACE}- {component}')

        # returns the shape instead of the transform.
        # geometry_name = component.split('.')[0]

        geometry_transform = get_related_transform(component)
        geometry_name = geometry_transform.nodeName()

        if geometry_name not in destination_geos:
            destination_geos[geometry_name] = []
        destination_geos[geometry_name].append(component)
    # pprint.pprint(destination_geos)
    return destination_geos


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


def export_skin_weights_to_file(item: Transform, file_path: Path) -> Path:
    """
    Export skin data as a json_file.
    Note: Supports several skinClusters on a single mesh.
    Args:
        item:
        file_path:

    Returns:
        File path to the exported skin weights data, or None if no skinCluster.

    Raises:
        NoSkinClusterError: if item is not deformed by any skinCluster.
        NoSkinWeightsData: if no skinWeights data could be found from item.

    """
    skin_clusters = get_skin_clusters(item)
    if not skin_clusters:
        raise NoSkinClusterError(f'Item: {item} is not deformed by any '
                                 f'skinCluster.')

    # for skin_cluster in skin_clusters:
    #     optimize_skin_cluster_weights_export_data(skin_cluster)

    weights_data = get_deformers_weights(item)
    if not weights_data:
        raise NoSkinWeightsData(f'No weights_data could be found from item '
                                f'{item}.')
    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(weights_data, file_path)

    return Path(file_path)


def import_skin_weights_from_file(item: Transform, file_path: Path,
                                  remap_dict: dict=None):
    """
    Import skin weights on given item
    Args:
        item:
        file_path:
        remap_dict:

    Returns:

    """
    assert item, f'Expected item, got: {item}.'
    # skin_clusters = get_skin_clusters(item)
    # if not skin_clusters:
    #     raise HistoryError('Given item has no skinCluster input.')

    file_name, file_extension = os.path.splitext(file_path)
    _ext = file_extension.lower()
    assert _ext.startswith('.'), ('Expected an extension starting with ., '
                                  f'got: {_ext}')

    _ext = _ext[1:]
    assert _ext in ('xml', 'json'), f'Expected xml or json, got: {_ext}'
    if _ext == 'json':
        return _import_skin_weights_from_json_file(item, file_path,
                                                   remap_dict=remap_dict)
    elif _ext == 'xml':
        return _import_skin_weights_from_xml_file(item, file_path,
                                                  ignore_missing=False)
    else:
        raise FileExtensionError(f'Unexpected file extension: {_ext}.')


def transfer_skin(source_geometry, dest_geometry, remap='.*;$1_glm'):
    """
    transfer skin weights from source_geometry to dest_geometry
    :param source_geometry:maya geometry deformed by a skinCluster
    :type source_geometry:
    :param dest_geometry:maya geometry that already has a skinCluster on it
    :type dest_geometry:
    :param remap:
    :type remap:
    :return:
    :rtype:
    """
    task_name = get_task_type()
    asset_data_directory = get_asset_data_directory()
    skin_export_path = get_task_skin_file_path(asset_data_directory, task_name,
                                               source_geometry)
    export_skin_weights_to_file(source_geometry, skin_export_path)

    if remap:
        # TODO - Implement
        raise NotImplementedError('Please implement a function to convert '
                                  'remap regex into a proper remap_dict to '
                                  'be passed to '
                                  'import_skin_weights_from_file function.')

    import_skin_weights_from_file(dest_geometry, skin_export_path)


def import_skin(item: object, file_path: str, ext: str=SKIN_DATA_EXT,
                remap: bool=None):
    """
    Import skin weights from given file_path with given file extension, on
    given item.
    Args:
        item: item deformed by a skinCluster
        file_path: file_path to the skin data
        ext: skin data file extension
        remap: state of the remap feature (default is None)

    Returns:

    """
    skin_cluster = get_skin_cluster(item)
    if not skin_cluster:
        raise HistoryError('Given item has no skinCluster input.')

    dirname = os.path.dirname(file_path)
    dirname = get_maya_path(dirname)

    basename = os.path.basename(file_path)

    method = 'index'
    result = pm.deformerWeights(basename,
                                im=True,
                                deformer=skin_cluster,
                                format=ext.upper(),
                                method=method,
                                remap=remap,
                                path=dirname)
    normalize_weights(item, skin_cluster)
    return result


def check_if_all_influences_exist(influences: List[str]) -> List[Joint]:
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
        LOGGER.info(f'influence: {influence}')
        influence_candidates = pm.ls(influence, recursive=True)
        LOGGER.info(f'influence_candidates: {influence_candidates}')
        if len(influence_candidates) == 1:
            valid_influence = influence_candidates[0]
            valid_influences.append(valid_influence)
        else:
            LOGGER.info(f'more than one candidate has been found for '
                        f'influence: {influence}: '
                        f'({len(influence_candidates)})'
                        f' {influence_candidates}')
            missing_influences.append(influence)
    if len(valid_influences) != len(influences):
        LOGGER.error('Some influences are missing:')
        print(missing_influences)
        raise MissingInfluencesError(missing_influences)
    return valid_influences


def get_initialized_skin_cluster(skin_cluster_data: DeformerData, item, i):
    """

    Args:
        skin_cluster_data:
        item:
        i: if not 0, skinCluster will be an extra skinCluster (multiple
        nodes on a single shape)

    Returns:

    """
    skin_cluster_name = skin_cluster_data.name
    influences = skin_cluster_data.influences
    LOGGER.info(f'skin_cluster_name: {skin_cluster_name}')
    LOGGER.info(f'influences: {influences}')

    valid_influences = check_if_all_influences_exist(influences)
    LOGGER.info(f'valid_influences: {valid_influences}')

    skin_cluster = get_existing_skin_cluster(skin_cluster_name, item, i)
    if skin_cluster:
        try:
            check_skin_cluster_influences(skin_cluster, valid_influences)
        except MissingInfluencesError as e:
            LOGGER.error(str(e))
            add_influences_to_skin_cluster(skin_cluster, e.missing_influences)
    else:
        args = (item, valid_influences)
        kwargs = {'name': skin_cluster_name}
        if i == 0:
            skin_cluster = create_skin_cluster(*args, **kwargs)
        else:
            skin_cluster = create_extra_skin_cluster(*args, **kwargs)
    check_skin_cluster_influences(skin_cluster, valid_influences)

    if not skin_cluster:
        raise RuntimeError(f'Unable to initialize any skin cluster from '
                           f'skin_cluster_data: {skin_cluster_data}, on item: '
                           f'{item}.')

    return skin_cluster

def add_skin_cluster_to_geometry(geometry, joints):
    LOGGER.info(f'Adding skin cluster to geometry: {geometry}')
    try:
        create_skin_cluster(geometry, joints)
    except RuntimeError as e:
        LOGGER.warning(str(e))
        create_extra_skin_cluster(geometry, joints)


def create_destination_skin_cluster_from_source(source: SkinCluster,
                                                destination: Transform):
    """
    Create a new skinCluster on destination geometry, based on given source
    skinCluster's parameters. A name, based on destination geometry's
    shortName, is automatically defined for the new skinCluster.
    Args:
        source: source skinCluster node.
        destination: destination geometry transform.

    Returns:
        Newly created skinCluster instance
    """
    skin_cluster_config_dict = get_skin_cluster_config_dict(source,
                                                            mirror=None)
    skin_cluster_config_dict[DeformerWeightsData.TYPE] = pm.objectType(source)
    skin_cluster_name = _get_skin_cluster_name(destination)
    skin_cluster_config_dict[DeformerWeightsData.NAME] = skin_cluster_name

    skin_cluster_data = DeformerData(skin_cluster_config_dict)
    skin_cluster = get_initialized_skin_cluster(skin_cluster_data,
                                               destination, i=0)
    return skin_cluster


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


def _import_skin_weights_from_json_file(item, file_path: Path,
                                        remap_dict: dict=None):
    deformers_data_list = get_deformers_weights_data_from_json_file(file_path)
    if not deformers_data_list:
        return False
    print_dict(remap_dict, 'remap_dict')
    for i, raw_skin_cluster_data_dict in enumerate(deformers_data_list):
        try:
            skin_cluster_data = DeformerData(raw_skin_cluster_data_dict)
            if remap_dict:
                skin_cluster_data.remap_influences(remap_dict)

            skin_cluster = get_initialized_skin_cluster(skin_cluster_data,
                                                        item, i)

            influences = skin_cluster_data.influences
            weights_dict = skin_cluster_data.weights
            pm.refresh()

            set_skin_cluster_weights(item.name(), skin_cluster.name(),
                                     influences, weights_dict)
        except DeprecatedDeformerDataError as e:
            DeprecatedDeformerDataError(f'{e}\nPlease re-export DeformerData '
                                        f'for item: {item}')
    return True


def prune_skin_weights(curve, value=0.1):
    source_skin_cluster = get_skin_cluster(curve)
    pm.skinPercent(source_skin_cluster, curve, pruneWeights=value)


def export_skin_through_deformer_weights_command(item, file_path,
                                             ext=SKIN_DATA_EXT):
    """
    Function to export skin data from a single skinCluster using the Maya
    deformerWeights command (Unused for now).
    Args:
        item:
        file_path:
        ext:

    Returns:

    """
    LOGGER.info(f'Exporting skin from item {item} to file_path: {file_path}.')
    if not item:
        raise RuntimeError('Cannot export skin from \'{}\'.'.format(item))
    deformers = get_skin_clusters(item)
    dirname = os.path.dirname(file_path)
    prepare_directory(dirname)
    basename = os.path.basename(file_path)
    export_path = pm.deformerWeights(basename, export=True, deformer=deformers,
                                     # format=ext,
                                     path=dirname)
    return export_path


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


def connect_shape_orig_to_skin_cluster(shape_orig: Mesh,
                                       skin_cluster: SkinCluster):
    shape_orig.worldMesh.connect(skin_cluster.input[0].inputGeometry, f=True)
    shape_orig.worldMesh.connect(skin_cluster.originalGeometry[0], f=True)


def connect_skin_cluster_to_geometry(skin_cluster: SkinCluster,
                                     geometry: Transform):
    no_intermediate_shape = geometry.getShape(noIntermediate=True)
    skin_cluster.outputGeometry[0].connect(no_intermediate_shape.inMesh,
                                           force=True)


def make_skin_cluster_unique(geometry: Transform, skin_cluster: SkinCluster):
    skin_clusters = get_skin_clusters(geometry)
    index = skin_clusters.index(skin_cluster)
    LOGGER.info(f'index: {index}')

    if len(skin_clusters) == 1:
        return skin_clusters, index
    elif skin_cluster not in skin_clusters:
        RuntimeError(f'SkinCluster: {skin_cluster} is not deforming geometry '
                     f'{geometry}')

    # skin_cluster_names = [_.nodeName() for _ in skin_clusters]
    # name_index = skin_cluster_names.index(skin_cluster.nodeName())
    # LOGGER.info(f'name_index: {name_index}')

    # if index > 0:

    shape_orig = get_shape_orig(skin_cluster, recursive=True)
    connect_shape_orig_to_skin_cluster(shape_orig, skin_cluster)
    connect_skin_cluster_to_geometry(skin_cluster, geometry)
    cmds.refresh()

    return skin_clusters, index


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


def reconnect_shape_orig(shape_orig: Shape, first_skin_cluster: SkinCluster):
    LOGGER.info(f'Connecting shape_orig.worldMesh[0] '
                f'{shape_orig.worldMesh[0]} -> '
                f'first_skin_cluster.input[0].inputGeometry'
                f' {first_skin_cluster.input[0].inputGeometry}')
    shape_orig.worldMesh[0].connect(first_skin_cluster.input[0].inputGeometry,
                                    f=True)


def reconnect_output_shape(last_skin_cluster: SkinCluster,
                           geometry: Transform):
    shape = geometry.getShape(noIntermediate=True)
    LOGGER.info(f'Connecting last_skin_cluster.outputGeometry[0] '
                f'{last_skin_cluster.outputGeometry[0]} -> shape.inMesh'
                f' {shape.inMesh}')
    last_skin_cluster.outputGeometry[0].connect(shape.inMesh, f=True)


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
    reconnect_shape_orig(shape_orig, first_skin_cluster)

    last_skin_cluster = skin_clusters[-1]
    reconnect_output_shape(last_skin_cluster, geometry)


def create_unique_skin_cluster_duplicate(
        geometry, skin_cluster,
        surface_association: SurfaceAssociation=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple=(InfluenceAssociation.LABEL,
                                      InfluenceAssociation.ONE_TO_ONE)):
    if isinstance(skin_cluster, str):
        skin_cluster = pm.PyNode(skin_cluster)

    skin_clusters = get_skin_clusters(geometry)
    index = skin_clusters.index(skin_cluster)
    LOGGER.info(f'index: {index}')

    skin_clusters, index = make_skin_cluster_unique(geometry, skin_cluster)

    depend_node = pm.duplicate(geometry, rr=True,
                             n=f'{geometry}_{skin_cluster}_skin_proxy_geo')[0]
    duplicate = pm.PyNode(depend_node)
    dest_skin_cluster = create_destination_skin_cluster_from_source(
            skin_cluster, duplicate)
    copy_skin(source_geo=geometry,
              destination_geo=duplicate,
              # component_selection=[duplicate, ],
              mirror=None,
              surface_association=surface_association,
              influence_association=influence_association)

    shape_orig = get_shape_orig(skin_cluster, recursive=True)
    restore_skin_clusters(shape_orig, skin_cluster, skin_clusters,
                          index, geometry)

    LOGGER.info(f'duplicate: {duplicate}')
    return duplicate


def add_missing_mirror_influences(skin_cluster) -> List[str]:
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
