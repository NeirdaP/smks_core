"""Deformers Module."""
import os

from maya import cmds as mc
import pymel.core as pm

from smks_core.exceptions import HistoryError
from smks_core.maya.attributes.report import report_attributes
from smks_core.maya.skinning.create import (create_skin_cluster,
                                            create_extra_skin_cluster, )
from smks_core.maya.skinning.get import (get_serialized_skin_influences,
                                         get_skin_cluster_weights,
                                         get_skin_cluster, )
from smks_core.maya.rigging.deformers.weights_data import (
    DeformerWeightsData, get_deformers_weights_data_from_json_file,
    DeformerData, )
from smks_core.maya.rigging.deformers.skinning import (
    remap_skin_data, get_skin_influences_from_xml, )
from smks_core.maya.files import get_maya_path
from smks_core.maya.pymel_tools import get_pymel_item
from smks_core.pipe.kabaret.burrow.tasks import get_current_task, get_task_name
from smks_core.pipe.path_tools import prepare_directory
from smks_core.pipe.directories import (get_asset_data_directory, )
from smks_core.pipe.file_paths import (get_task_skin_file_path,
                                       )
from smks_core.pipe.config import DataTypesExtensions

from smks_core.python.json_tools import write_json_file
from smks_core.logging import LOGGER, Indent

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.decorators import undoable
from smks_core.maya.deformers import (PM_DEFORMER_TYPES,
                                      get_history_deformers)
from smks_core.maya.node_types import NodeTypes

from smks_core.maya.skinning.skin_weights import normalize_weights
from smks_core.maya.xforms import PM_TRANSFORM_TYPES


SKIN_DATA_EXT = DataTypesExtensions.SKIN


def get_handle_shape_attributes(handle_shape, indent=0):
    """
    Get a list of connectable attributes from handle shape that are connected
    to the deformer by Maya during any deformer creation
    :param handle_shape:
    :type handle_shape:
    :return:
    :rtype:
    """
    if not isinstance(handle_shape, (pm.nt.DeformSquash, pm.nt.DeformBend)):
        raise TypeError(f'Expected a deformer handle shape, got item of type: {type(handle_shape)}')

    ind = Indent(indent)
    non_linear_attrs = []
    LOGGER.debug(handle_shape)
    # attrs = pm.listAttr(handle_shape, m=True, c=True)
    attrs = ['deformerData', ]
    if attrs:
        # print('Found {} attrs'.format(len(attrs)))

        for attr in attrs:
            full_attr = f'{handle_shape}.{attr}'
            print(f'    - {full_attr}')
            connections = pm.listConnections(full_attr, type='nonLinear', c=True, p=True, s=False,
                                             d=True)
            for connection in connections:
                src_attr, dest_attr = connection
                LOGGER.info(f'dest_attr: {dest_attr.get(cb=True)}')
                if dest_attr.get(k=True):
                    non_linear_attrs.append(src_attr)

    if not non_linear_attrs:
        raise AttributeError(f'Unable to find any nonLinear attribute from handle_shape '
                             f'{handle_shape}.')
    non_linear_attrs.reverse()
    for non_linear_attr in non_linear_attrs:
        LOGGER.info(f'{ind.nt(1)}- {non_linear_attr} ({pm.getAttr(non_linear_attr)}.')

    return non_linear_attrs


def get_deformer_attributes(deformer):
    """
    Return given deformer's keyable attributes.
    Args:
        deformer: nonLinear deformer node.

    Returns: list of keyable attributes

    Raises:
        AssertionError: if given input is not a deformer.

    """
    assert isinstance(deformer, PM_DEFORMER_TYPES), (f'Expected a deformer of type: '
                                                     f'{PM_DEFORMER_TYPES}, got: {deformer} of '
                                                     f'type: {type(deformer)}.')
    return pm.listAttr(deformer, m=True, c=True, k=True)



@undoable
def report_deformer_attributes(deformer, leader_transform, custom_name='', indent=0):
    """
    Report Deformer Attributes onto dest item.
    :param deformer:
    :type deformer: deformerHandleShape
    :param leader_transform: transform node that will hold the new leader
    attributes
    :type leader_transform: transform
    :param custom_name:
    :type custom_name: str, unicode
    :param indent: logger indent value
    :type indent: int
    :return: True if success
    :rtype: list
    """
    assert isinstance(deformer, PM_DEFORMER_TYPES), (f'Expected a deformer of type: '
                                                     f'{PM_DEFORMER_TYPES}, got: {deformer} of '
                                                     f'type: {type(deformer)}.')
    assert isinstance(leader_transform, PM_TRANSFORM_TYPES), (f'Expected a dest_transform of type: '
                                                            f'{PM_TRANSFORM_TYPES}, got: '
                                                            f'{leader_transform} of type: '
                                                            f'{PM_TRANSFORM_TYPES}.')
    ind = Indent(indent)

    LOGGER.info(f'deformer: {deformer}')

    LOGGER.info(f'dest_transform: {leader_transform}')
    if not pm.objExists(leader_transform):
        raise RuntimeError(f'Given dest_transform {leader_transform} does not exist.')

    # get attr list
    deformer_attributes = get_deformer_attributes(deformer)

    # Reporting Deformer Attributes
    LOGGER.info(f'Reporting {len(deformer_attributes)} deformer attributes:')

    # Adding Separator attribute
    add_attr(leader_transform, 'separator', deformer.upper())

    for deformer_attribute in deformer_attributes:
        LOGGER.info(f'{ind.nt(1)}- {deformer_attribute}')

    reported_attributes = report_attributes(source_item=leader_transform,
                                            destination_item=deformer,
                                            attrs=deformer_attributes,
                                            prefix=custom_name)
    return reported_attributes


def add_non_linear(geometries, deformer_type, name=None, controller=None,
                   custom_name='', remove_list=tuple(),
                   hide=('envelope', 'highBound', 'lowBound')):
    """
    Add Non-Linear deformer.
    :param geometries:
    :param deformer_type:
    :param name:
    :param controller:
    :param custom_name:
    :param remove_list: (tuple)
    :param hide: list of attribute name suffixes that should be hidden.
    :return:
    """
    assert geometries, f'Expected geometries, got: {geometries}'
    valid_deformers = (NodeTypes.WAVE, NodeTypes.BEND, NodeTypes.SQUASH)
    assert deformer_type in valid_deformers, (
        f'Expected a deformer_type of type: {valid_deformers}, '
        f'got: {deformer_type}.')

    # Create deformer
    deformer, handle = pm.nonLinear(geometries, type=deformer_type, name=name)
    assert deformer, f'Expected deformer, got: {deformer}'

    connections = pm.listConnections(f'{deformer}.message')
    deformer_set = None
    for connected_node in connections:
        if connected_node.type() == 'objectSet':
            deformer_set = str(connected_node)

    if name:
        pm.rename(deformer, name)
        pm.rename(handle, f'{name}_handle')
        if deformer_set:
            new_name = f'{name}_set'
            LOGGER.info(f'Renaming {deformer_set} into {new_name}')
            pm.rename(deformer_set, new_name)

    LOGGER.info(f'Created deformer {deformer} and handle {handle} and deformer_set {deformer_set}.')

    if controller:
        # Report Attributes on Controller
        # maya.mel.eval('amSrc(amPath()+"librairies/amAttr_lib.mel");')
        remove_cmd = '{'
        if remove_list:
            for idx, item in enumerate(remove_list):
                LOGGER.info(f'idx: {idx}, item: {item}')
                if idx > 0:
                    remove_cmd += ', '
                    LOGGER.info(f'remove_cmd: {remove_cmd}')
                remove_cmd += f'"{item}"'
                LOGGER.info(f'remove_cmd: {remove_cmd}')

        remove_cmd += '}'
        LOGGER.debug(f'remove_cmd: {remove_cmd}')
        # mel_command = (
        #     'amReportDeformerAttrs("%s", "%s", %s);'
        #     % (deformer, controller, remove_cmd))
        # print mel_command
        # maya.mel.eval(mel_command)

        reported_attributes = report_deformer_attributes(
            deformer, leader_transform=controller, custom_name=custom_name)
        if hide:
            for attr in reported_attributes:
                for suffix in hide:
                    if attr.attrName().endswith(suffix):
                        attr.set(keyable=False)
        # attributes.report_attributes(
        #     src_item=deformer,
        #     attrs=,
        #     dest_item=controller)
    return handle


def add_wave_deformer(geometries, name=None, controller=None, remove_list=()):
    """Add Wave Deformer."""
    return add_non_linear(geometries, deformer_type='wave', name=name,
                          controller=controller, remove_list=remove_list)


# @undoable
def disable_deformers(item, exclude_types=[]):
    """Disable Deformers."""
    disabled_envelopes = []
    deformers = get_history_deformers(item)
    envelope_attrs = [deformer.envelope for deformer in deformers]
    if envelope_attrs:
        LOGGER.info(f'Found {len(envelope_attrs)} envelope_attrs: {envelope_attrs}')
    for envelope_attr in envelope_attrs:
        if pm.getAttr(envelope_attr):
            pm.setAttr(envelope_attr, 0)
            disabled_envelopes.append(envelope_attr)
    return disabled_envelopes


def add_ff_deformer(geometries):
    pass


def is_skin_cluster(deformer):
    return isinstance(deformer, pm.nt.SkinCluster)

def get_deformer_weights(item, deformer):
    deformer_weights = []
    raise NotImplementedError('Please implement first.')
    return deformer_weights


def get_deformers_weights(item):
    """
    Get serialized deformer weights for export and saving as json data.
    Args:
        item:

    Returns:

    """
    deformers = get_history_deformers(item)
    deformers_weights = []
    for deformer in deformers:
        deformer_weights_dict = {
            DeformerWeightsData.NAME: deformer.nodeName(),
            DeformerWeightsData.TYPE: deformer.type()}
        if is_skin_cluster(deformer):
            deformer_weights_dict[DeformerWeightsData.INFLUENCES] = (
                get_serialized_skin_influences(deformer))
            deformer_weights_dict[DeformerWeightsData.WEIGHTS] = (
                get_skin_cluster_weights(item, deformer))
        else:
            deformer_weights_dict[DeformerWeightsData.WEIGHTS] = (
                get_deformer_weights(item, deformer))
        deformers_weights.append(deformer_weights_dict)
    return deformers_weights


def export_skin(item, file_path):
    """
    Export skin data as a json_file.
    Note: Supports several skinClusters on a single mesh.
    Args:
        item:
        file_path:

    Returns:

    """
    weights_data = get_deformers_weights(item)
    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(weights_data, file_path)


def remap_influences_into_new_file(skin_cluster_data, file_path,
                                   ext=SKIN_DATA_EXT):
    """
    remap given skin_cluster_data and save them into a new file.
    Args:
        skin_cluster_data dict:
        file_path str:
        ext ext:

    Returns:

    """
    dirname = os.path.dirname(file_path)
    dirname = get_maya_path(dirname)

    basename = os.path.basename(file_path)
    if SKIN_DATA_EXT != ext:
        raise RuntimeError(f'Expected a file extension of type '
                           f'\'{ext}\', got \'{SKIN_DATA_EXT}\'.')

    basename = basename.replace(f'.{SKIN_DATA_EXT}',
                                f'_remaped.{SKIN_DATA_EXT}')

    mc.progressWindow(title='Remapping Skin Data...', progress=0,
                      status=f'Reading Skin Data\'s degree {0}',
                      maxValue=len(skin_cluster_data),
                      isInterruptable=False)

    length_before_remap = len(skin_cluster_data)
    remap_skin_data(skin_cluster_data, 'source', suffix='_glm')
    length_after_remap = len(skin_cluster_data)
    assert length_after_remap == length_before_remap, ('Remape seems to have '
                                                       'changed the skin '
                                                       'data\'s length.')
    mc.progressWindow(endProgress=1)

    # add a 'remapped' suffix to the file name to save it to a different
    # location
    remapped_file_path = os.path.join(dirname, basename)

    write_json_file(skin_cluster_data, remapped_file_path,
                    progress_callback=False)


def set_skin_cluster_weights_old(basename, skin_cluster, ext, method, remap,
                                 dirname):
    """
    Sets the skin cluster weights using deformersWeights command.
    WARNING: Only supports singleSkinClusters
    Args:
        basename:
        skin_cluster:
        ext:
        method:
        remap:
        dirname:

    Returns:

    """
    return pm.deformerWeights(basename, im=True, deformer=skin_cluster,
                                format=ext.upper(), method=method,
                                remap=remap, path=dirname)


def import_skin(item, file_path, ext=SKIN_DATA_EXT, remap=None):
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


def set_skin_cluster_weights(item, skin_cluster_weights_data, skin_cluster):
    """

    Args:
        item (pm.nt.Transform): item that the skinCluster deforms
        skin_cluster_weights_data (list): list of vertex_index/transform_value
        tuples.
        skin_cluster (pm.nt.SkinCluster):

    Returns:

    """
    item = get_pymel_item(item)
    for vertex_index, transform_value in skin_cluster_weights_data:
        vertex = item.vtx[vertex_index]
        LOGGER.info(f'pm.skinPercent({skin_cluster}, {vertex}, '
                    f'transformValue={transform_value})')
        pm.skinPercent(skin_cluster, vertex, transformValue=transform_value)
    normalize_weights(item, skin_cluster)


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
        weights = skin_cluster_data.weights
        pm.refresh()
        set_skin_cluster_weights(item, weights, skin_cluster)
    return True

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
