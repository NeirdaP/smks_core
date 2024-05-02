import os

from maya import cmds as mc
from pymel import core as pm

from smks_core.exceptions import HistoryError

from smks_core.logging import Indent, LOGGER, BALISE, SPACE

from smks_core.maya.decorators import undoable
from smks_core.maya.deformers.get import get_deformers_weights

from smks_core.maya.deformers.skin_clusters.config import (
    SurfaceAssociationsEnum)
from smks_core.maya.deformers.skin_clusters.create import (
    create_skin_cluster, create_extra_skin_cluster)

from smks_core.maya.deformers.skin_clusters.data.tools import (
    remap_influences_into_new_file)

from smks_core.maya.deformers.skin_clusters.get import (_check_geo,
                                                        _get_skin_cluster_config_dict,
                                                        _get_mirror_influences,
                                                        get_skin_cluster,
                                                        get_skin_clusters,
                                                        get_skin_influences_from_xml,
                                                        get_skin_cluster_weights)

from smks_core.maya.deformers.skin_clusters.set import (
    set_skin_cluster_weights, normalize_weights)

from smks_core.maya.deformers.weights_data import (
    get_deformers_weights_data_from_json_file, DeformerData)

from smks_core.maya.files import get_maya_path

from smks_core.maya.shapes import get_atomic_components

from smks_core.pipe.directories import get_asset_data_directory
from smks_core.pipe.file_paths import get_task_skin_file_path, SKIN_DATA_EXT
from smks_core.pipe.kabaret.burrow.tasks import get_current_task, get_task_name
from smks_core.pipe.path_tools import prepare_directory

from smks_core.python.json_tools import write_json_file


def _import_skin_weights_from_xml_file(item, file_path, ignore_missing=False):
    """
    Function that imports skin data from an xml file onto given item.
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


@undoable
def copy_skin(source_geo, destination_geo, component_selection=(),
              mirror=None,
              surface_association=SurfaceAssociationsEnum.CLOSEST_POINT,
              influence_association=('label', 'oneToOne')):
    """
    Copy Skin form source geometry to destination geometry.
    :param source_geo: Skinned geometry
    :param destination_geo: Geometry to copy skin weights onto
    :param component_selection: optional destination geometry components to
    copy skin weights onto.
    :param mirror: Tuple or List of (search, replace) strings
    :param surface_association: The surfaceAssociation flag controls how the
    weights are transferred between the surfaces: "closestPoint", "rayCast",
    or "closestComponent". The default is closestComponent.
    :type surface_association: str
    :param influence_association: The influenceAssociation flag controls how the
    influences on the source and target skins are matched up. The flag can be
    included multiple times to specify multiple association schemes that will be
    invoked one after the other until all influences have been matched up.
    Supported values are "closestJoint", "closestBone", "label", "name",
    "oneToOne". The default is closestJoint.
    :type influence_association: tuple
    :return: None
    """
    ind = Indent(0)
    LOGGER.info(BALISE)
    LOGGER.info('Copying skin...')

    _check_geo(source_geo)
    _check_geo(destination_geo)

    source_skin_cluster = get_skin_cluster(source_geo)
    if source_skin_cluster is None:
        raise RuntimeError(f"Expected skinCluster deforming source_geo "
                           f"{source_geo}, got: {source_skin_cluster}.")

    config_dict = _get_skin_cluster_config_dict(source_skin_cluster)
    source_influences = config_dict.pop('influence')
    if mirror:
        search, replace = mirror
        source_influences = _get_mirror_influences(source_influences, search,
                                                   replace)

    # Getting destination_skinCluster -------------------------------------
    LOGGER.debug(f"{ind.nt(1)}Getting destination_skinClusters from "
                 f"destination_geo...")
    dest_skin_cluster = get_skin_cluster(destination_geo)
    if not dest_skin_cluster:
        LOGGER.debug(f"{ind.nt(2)}No skinCluster found on destination_geo. "
                     f"Creating a new one...")
        dest_skin_cluster = create_skin_cluster(destination_geo,
                                                source_influences,
                                                **config_dict)
    LOGGER.debug(f"{ind.nt(4)}dest_skin_cluster: '{dest_skin_cluster}'...")

    if not dest_skin_cluster:
        raise RuntimeError(f"No skinCluster could be created in destination_geo"
                           f" {destination_geo}.")
    # ---------------------------------------------------------------------

    LOGGER.debug(f"{ind.nt(3)}Checking the amount of influences on each "
                 f"skinCluster ...")
    LOGGER.debug(f"{ind.nt(3)}destination_skinCluster: '{dest_skin_cluster}'"
                 f"...")
    destination_influences = pm.skinCluster(dest_skin_cluster, q=True, inf=True)
    LOGGER.debug(f"{ind.nt(4)}destination_influences "
                 f"({len(destination_influences)}): ")
    for destination_influence in destination_influences:
        LOGGER.debug(f'{ind.nt(5)}{destination_influence}')
    # -----------------------------------------------------------------

    # Getting destination influences -------------------------------
    for source_influence in source_influences:
        if source_influence not in destination_influences:
            LOGGER.debug(f"{ind.nt(5)}Adding missing influence "
                         f"{source_influence} to skinCluster "
                         f"{dest_skin_cluster}...")
            pm.skinCluster(dest_skin_cluster, edit=True, lockWeights=True,
                           weight=0, addInfluence=source_influence)
    # -----------------------------------------------------------------

    # Getting destination maximumInfluences ---------------------------
    LOGGER.debug(f"{ind.nt(3)}Getting the maximumInfluences parameter from "
                 "destination_skinCluster...")
    dest_max_influences = pm.skinCluster(dest_skin_cluster, query=True,
                                         maximumInfluences=True)
    LOGGER.debug(f"{ind.nt(4)}dest_max_influences: {dest_max_influences}")

    # Updating max influences if needed -------------------------------
    if config_dict.get('obeyMaxInfluences', False):
        source_max_influences = config_dict.get('maximumInfluences', 0)
        if source_max_influences > dest_max_influences:
            LOGGER.debug(f"{ind.nt(4)}source_max_influences: "
                         f"{source_max_influences}")
            pm.skinCluster(dest_skin_cluster, edit=True,
                           maximumInfluences=source_max_influences)
    # -----------------------------------------------------------------

    # Copying skinWeights from source to destination skinCluster ------
    LOGGER.debug(f"{ind.nt(3)}Updating destination_skinCluster "
                 f"({dest_skin_cluster}) weights from source_skinCluster "
                 f"({source_skin_cluster})...")
    copy_weights_dict = {'surfaceAssociation': surface_association,
                         'influenceAssociation': influence_association,
                         'noMirror': True}
    if mirror:
        copy_weights_dict['noMirror'] = False
        if mirror == ('l', 'r'):
            copy_weights_dict['mirrorInverse'] = True
        elif mirror == ('r', 'l'):
            copy_weights_dict['mirrorInverse'] = False
        else:
            raise RuntimeError(f'Expected l, r or r, l mirror tuple, got: '
                               f'{mirror}.')
        LOGGER.info('Copying skinWeights in mirror mode...')
        LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
        LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
        LOGGER.info(f'copy_weights_dict: {copy_weights_dict}')
        pm.copySkinWeights(ss=source_skin_cluster, ds=dest_skin_cluster,
                           mirrorMode='YZ', **copy_weights_dict)
    else:
        if component_selection:
            current_selection = pm.ls(sl=True)
            LOGGER.debug(f"{ind.nt(3)}Selecting source_geo ({source_geo}) and "
                         f"component_selection ({component_selection})...")
            pm.select(source_geo, component_selection, replace=True)
            LOGGER.debug(f"{ind.nt(3)}Copying skin weights from selection "
                         f"{pm.ls(sl=True)}...")
            LOGGER.debug('Copying skinWeights...')
            LOGGER.info(f'selection: {pm.ls(sl=True)}')
            LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            LOGGER.info(f'copy_weights_dict: {copy_weights_dict}')
            pm.copySkinWeights(sourceSkin=source_skin_cluster,
                               # destinationSkin=dest_skin_cluster,
                               **copy_weights_dict)
            pm.select(current_selection, replace=True)
        else:
            LOGGER.debug(f"{ind.nt(3)}Copying skin weights from "
                         f"source_skinCluster ({source_skin_cluster}) to "
                         f"destination_skinCluster ({dest_skin_cluster})")
            LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
            LOGGER.info(f'dest_skin_cluster: {dest_skin_cluster}')
            LOGGER.info(f'copy_weights_dict: {copy_weights_dict}')
            pm.copySkinWeights(sourceSkin=source_skin_cluster,
                               destinationSkin=dest_skin_cluster,
                               **copy_weights_dict)


@undoable
def copy_skin_vertices(source_geo, destination_items):
    """
    Copy Skin Influences from a source geometry, on just a few components.
    """
    if not destination_items:
        raise ValueError('Expected a list of destination items, got {}'.format(
            destination_items))
    LOGGER.info('destination_items:')
    for item in destination_items:
        LOGGER.info(f'{SPACE}- {item}')

    destination_components = get_atomic_components(destination_items)
    destination_geos = {}
    LOGGER.info('destination_components:')
    for component in destination_components:
        LOGGER.info(f'{SPACE}- {component}')
        geometry_name = component.split('.')[0]
        if geometry_name not in destination_geos:
            destination_geos[geometry_name] = []
        destination_geos[geometry_name].append(component)

    # pprint.pprint(destination_geos)

    for geo, components in destination_geos.items():
        copy_skin(source_geo, geo, component_selection=components)


def export_skin(item, file_path):
    """
    Export skin data as a json_file.
    Note: Supports several skinClusters on a single mesh.
    Args:
        item:
        file_path:

    Returns:

    """
    # weights_data = get_deformers_weights(item)
    # skin_clusters = get_skin_clusters(item)
    # weights_data = get_skin_cluster_weights(item, )
    weights_data = get_deformers_weights(item)

    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(weights_data, file_path)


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
    current_task = get_current_task()
    task_name = get_task_name(current_task)
    asset_data_directory = get_asset_data_directory()
    skin_export_path = get_task_skin_file_path(asset_data_directory, task_name,
                                               source_geometry)
    export_skin(source_geometry, skin_export_path)
    import_skin_weights_from_file(dest_geometry, skin_export_path, remap=remap)


def import_skin_weights_from_file(item, file_path, ext=SKIN_DATA_EXT,
                                  remap=None):
    """
    Import skin weight on selected item
    :param item: maya deformable item
    :type item: pm.nt.Transform
    :param file_path:
    :type file_path: Path
    :param ext: file extension
    :type ext: str
    :param remap:
    :type remap:
    :return:
    :rtype:
    """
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
        return _import_skin_weights_from_json_file(item, file_path, ext=ext,
                                                   remap=remap)
    elif _ext == 'xml':
        return _import_skin_weights_from_xml_file(item, file_path,
                                                  ignore_missing=False)
    else:
        raise RuntimeError(f'Unexpected file extension: {_ext}.')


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


def _import_skin_weights_from_json_file(item, file_path, ext=SKIN_DATA_EXT,
                                        remap=None):
    deformers_data = get_deformers_weights_data_from_json_file(file_path)
    if not deformers_data:
        return False
    for raw_skin_cluster_data in deformers_data:
        LOGGER.info(f'raw_skin_cluster_data: {raw_skin_cluster_data}')
        skin_cluster_data = DeformerData(raw_skin_cluster_data)
        LOGGER.info(f'skin_cluster_data.name: {skin_cluster_data.name}')
        skin_cluster = get_initialized_skin_cluster(skin_cluster_data, item)
        LOGGER.info(f'skin_cluster: {skin_cluster}')

        # influences = skin_cluster_data.influences
        if remap:
            remap_influences_into_new_file(raw_skin_cluster_data, file_path,
                                           ext=ext)
        influences = skin_cluster_data.influences
        weights = skin_cluster_data.weights
        pm.refresh()
        set_skin_cluster_weights(item, influences, weights, skin_cluster)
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


def get_initialized_skin_cluster(skin_cluster_data, item=None, **kwargs):
    """
    Returns a skin cluster, weather it exists or not.
    Args:
        skin_cluster_data:
        item:
        **kwargs:

    Returns:

    """
    skin_cluster_name = skin_cluster_data.name

    assert skin_cluster_name, (f'Expected a skin_cluster_name, got: '
                               f'{skin_cluster_name}')
    skin_cluster = None
    try:
        skin_cluster = pm.PyNode(skin_cluster_name)
    except pm.MayaNodeError as e:
        LOGGER.warning(str(e))
        LOGGER.warning('Unable to find any existing skinCluster node named: '
                       f'{skin_cluster_name}.')
        skin_cluster = None

    influences = skin_cluster_data.influences
    args = (item, influences)
    kwargs = {'name': skin_cluster_name}
    LOGGER.warning(f'Creating skinCluster with args: {args} and kwargs: '
                   f'{kwargs}.')

    if not skin_cluster:
        try:
            skin_cluster = create_skin_cluster(*args, **kwargs)
        except Exception as e:
            LOGGER.warning(str(e))
            LOGGER.warning('Unable to create any skinCluster with args: '
                           f'{args} and kwargs: {kwargs}.')
            skin_cluster = None

    if not skin_cluster:
        try:
            skin_cluster = create_extra_skin_cluster(*args, **kwargs)
        except Exception as e:
            LOGGER.warning(str(e))
            LOGGER.warning('Unable to create any extra skinCluster with args: '
                           f'{args} and kwargs: {kwargs}.')

    if not skin_cluster:
        raise RuntimeError(f'Unable to initialize skin cluster from '
                           f'skin_cluster_data: {skin_cluster_data}, item: '
                           f'{item}.')

    _influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    LOGGER.info(f'_influences: {_influences}')
    assert influences == _influences, (f'Expected influences'
                                       f' {influences}, got '
                                       f'_influences: {_influences}.')
    return skin_cluster


def reset_skin(deform=None, color_mode='seq_idx', fromsel=True):
    """
    Refresh bind pre-matrices of given skinClusters.
    :param str or None color_mode:
    :param list deform: List of skinClusters
    :param bool fromsel: Get skinClusters to process from current selection
    :return:
    """
    sel = mc.ls(sl=1)
    maya_version = mc.about(v=1)
    all_infs = []

    if fromsel:
        cplist = mc.polyListComponentConversion(sel, tv=1)
        obj = list(set([a.split('.')[0] for a in cplist]))
        deform = [
            i for j in
            tuple(mc.ls(mc.listHistory(a), typ='skinCluster') for a in obj)
            for i in j]

    for item in deform:
        infs = mc.skinCluster(item, q=1, inf=1)
        all_infs += infs

        dagpose = mc.listConnections(infs, t='dagPose')
        if dagpose:
            mc.delete(dagpose)

        # Get number of used influence from last matrix attribute index
        macount = int(
            mc.listAttr(item + '.ma', m=1)[-1].split('[')[1][:-1]) + 1

        # Get ordered list of influences including disconnected matrix input
        ma = [a[0] for a in (
            mc.listConnections(item + '.ma[{0}]'.format(i), s=1, d=0) or ['']
            for i in range(macount))]
        infidx = [ma.index(i) for i in infs]

        for i, inf in enumerate(infs):
            wim = mc.getAttr(inf + '.wim')
            if mc.getAttr('{}.pm[{}]'.format(item, infidx[i]), se=1):
                mc.setAttr(
                    '{}.pm[{}]'.format(item, infidx[i]), typ='matrix', *wim)
            if not mc.objExists(inf + '.liw'):
                mc.addAttr(
                    inf, ln='lockInfluenceWeights', sn='liw', at='bool',
                    ci=True, min=0, max=1)
            try:
                mc.connectAttr(inf + '.liw', '{}.lw[{}]'.format(
                    item, infidx[i]), f=True)
                mc.connectAttr(inf + '.obcc', '{}.ifcl[{}]'.format(
                    item, infidx[i]), f=True)
            except Exception as e:
                pass

        # New oddity in Maya 2016 ...
        if int(maya_version) >= 2016:
            mc.skinCluster(item, e=1, rbm=True)

        # Refresh geometry matrix
        geo = mc.skinCluster(item, q=1, g=1)
        if geo:
            gm = mc.getAttr(geo[0] + '.wm')
            if mc.getAttr('{}.gm'.format(item), se=1):
                mc.setAttr(item + '.gm', *gm, type='matrix')

        print(item + ' reset done.')

    mc.select(all_infs, r=1)
    mc.dagPose(sl=True, s=1, bp=True, n='bindPose1')

    mc.select(sel, r=1)


def remove_unused_influences(item, target_influences: list):
    """
    removeUnusedInfluences from given skin_cluster.
    The MEL version runs slowly, over every influence one at a time.
    Args:
        item:
        target_influences: target_influences (optional) allows to look for
        unused influences only in this list instead of all the skin
        cluster's influence

    Returns: list of removed influences
    """
    skin_cluster = get_skin_cluster(item)
    all_influences = pm.skinCluster(skin_cluster, q=True, inf=True)
    weighted_influences = pm.skinCluster(skin_cluster, q=True, wi=True)
    unused_influences = [
        inf for inf in all_influences if inf not in weighted_influences]
    if target_influences:
        unused_influences = [
            inf for inf in all_influences
            if inf in target_influences
            if inf not in weighted_influences
        ]
    LOGGER.info('{}/{} influences appear to be unused.'.format(
        len(unused_influences), len(all_influences)))
    LOGGER.info('unused_influences')
    for influence in unused_influences:
        LOGGER.info('{}- {}'.format(SPACE, influence))
    pm.skinCluster(skin_cluster, e=True, removeInfluence=unused_influences)
    LOGGER.info('Removed {} unused influences.'.format(
        len(unused_influences)))
    return unused_influences
