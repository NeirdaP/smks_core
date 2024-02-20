"""Skin Tools Module."""
import os
import ast

import maya.cmds as mc
import pymel.core as pm

import xml.etree.ElementTree as ET

from smks_core.logging import LOGGER, SPACE, BALISE, Indent

from smks_core.exceptions import HistoryError, MayaVersionError
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION

from smks_core.pipe import kabaret_tools as kbt
from smks_core.pipe import path_tools
from smks_core.pipe import SKIN_DATA_EXT

from smks_core.utils.maya.attributes.add import add_attr
from smks_core.utils.python import json_tools
from smks_core.utils.maya import decorators
from smks_core.utils.maya import files
from smks_core.utils.maya import scene
from smks_core.utils.maya import shapes
from smks_core.utils.maya.skinning.create import create_skin_cluster
from smks_core.utils.maya.skinning.get import get_skin_data
from smks_core.utils.maya.skinning.get import get_skin_cluster
from smks_core.utils.maya.skinning.skin_weights import normalize_weights
from smks_core.utils.maya.skinning.skin_weights import set_skin_data_from_dict


SKIN_ATTR_NAME = DEFAULT_NAMING_CONVENTION.get_attr_name('skin')
LOGGER.debug('SKIN_ATTR_NAME: {}'.format(SKIN_ATTR_NAME))


class SurfaceAssociationsEnum:
    CLOSEST_POINT = "closestPoint"
    RAY_CAST = "rayCast"
    CLOSEST_COMPONENT = "closestComponent"


SURFACE_ASSOCIATIONS = (SurfaceAssociationsEnum.CLOSEST_POINT,
                        SurfaceAssociationsEnum.RAY_CAST,
                        SurfaceAssociationsEnum.CLOSEST_COMPONENT)


class InfluenceAssociationsEnum:
    CLOSEST_JOINT = "closestJoint"
    CLOSEST_BONE = "closestBone"
    LABEL = "label"
    NAME = "name"
    ONE_TO_ONE = "oneToOne"


INFLUENCE_ASSOCIATIONS = (None,
                          InfluenceAssociationsEnum.CLOSEST_JOINT,
                          InfluenceAssociationsEnum.CLOSEST_BONE,
                          InfluenceAssociationsEnum.LABEL,
                          InfluenceAssociationsEnum.NAME,
                          InfluenceAssociationsEnum.ONE_TO_ONE)


def _check_geo(geo, indent=0):
    ind = Indent(indent)
    if not pm.objExists(geo):
        raise RuntimeError(f"{ind.nt()}geo '{geo}' doesn't exist")
    LOGGER.debug(f'{ind.nt(1)}source_geo: {geo}')


def _get_mirror_influences(source_influences, search, replace, indent=0):
    ind = Indent(indent)
    mirror_influences = list(source_influences)
    for i, influence in enumerate(source_influences):
        influence_parts = influence.split('_')
        for p, part in enumerate(influence_parts):
            if part == search:
                influence_parts[p] = part.replace(search, replace)
        mirror_influence = '_'.join(influence_parts)

        if pm.objExists(mirror_influence):
            LOGGER.debug(f'{ind.nt(5)}Found matching mirror influence '
                         f'that exists: {mirror_influence}')
            mirror_influences[i] = mirror_influence
    LOGGER.debug(f"{ind.nt(4)}source_influences (after mirror) "
                 f"({len(source_influences)}): ")
    return mirror_influences


def _get_skin_cluster_config_dict(source_skin_cluster, indent=0):
    ind = Indent(indent)
    config_dict = {}
    parameters = ('influence', 'obeyMaxInfluences', 'maximumInfluences')
    for key in parameters:
        LOGGER.debug(f"{ind.nt(3)}Getting the {key} parameter from "
                     f"source_skinCluster...")
        config_dict[key] = pm.skinCluster(
            source_skin_cluster, **{'query': True, key: True})

    LOGGER.debug(f"{ind.nt(4)}source_dict ({len(config_dict)}): ")
    # pprint.pprint(config_dict)
    return config_dict


@decorators.undoable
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


@decorators.undoable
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

    destination_components = shapes.get_atomic_components(destination_items)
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


def get_skin_dict(skin_backup):
    """Get skin Dict from skin backup."""
    LOGGER.debug('skin_backup: {}'.format(skin_backup))

    skin_data = mc.getAttr('.'.join([skin_backup, SKIN_ATTR_NAME]))
    LOGGER.debug('skin_data: {}'.format(skin_data))

    skin_data = ast.literal_eval(skin_data)
    # skin_data = dict(skin_data)
    LOGGER.debug('skin_data: {}'.format(skin_data))
    return skin_data


def set_skin_dict(skin_backup, value):
    """Set Skin dict as new string attribute's value."""
    return add_attr(skin_backup, 'string', ln=SKIN_ATTR_NAME, dv=value)


def store_skin(geometry):
    """Store geometry's skin data."""

    skin_data = get_skin_data(geometry)

    nice_name = geometry
    for separator in '|:':
        nice_name = nice_name.split(separator)[-1]

    skin_backup = mc.createNode('transform', name=f'{nice_name}_skin_data')

    set_skin_dict(skin_backup, skin_data)
    return skin_backup


@decorators.undoable
def restore_skin_old(geometry, skin_backup, new_influences=[]):
    """Restore skin data from a skin_backup item onto given geometry."""
    skin_data = get_skin_dict(skin_backup)
    updated_skin_dict = update_skin_dict_missing_influences(
        skin_data, new_influences)
    set_skin_data_from_dict(geometry, updated_skin_dict)
    # return True


def get_skin_influences_from_xml(xml_file_path):
    """

    Args:
        xml_file_path (str):

    Returns (list): list of influences stored in the xml file.

    """
    tree = ET.parse(xml_file_path)
    root = tree.getroot()
    print(root)
    skin_influences = []
    for child in root:
        print(child.tag, child.attrib)
        source = child.attrib.get('source')
        if source:
            skin_influences.append(source)
    return skin_influences


def get_skin_data_dict_from_json(json_file_path):
    """
    Get a dict from json file at given file_path
    """
    ind = Indent(0)
    LOGGER.debug(f'{ind.nt()}Getting skin_data_dict from file_path:'
                 f' {json_file_path}')

    basename = os.path.basename(json_file_path)
    LOGGER.debug(f'{ind.nt(1)}basename: {basename}')

    file_name, file_extension = os.path.splitext(basename)
    LOGGER.debug(f'{ind.nt(1)}file_name: {file_name}')
    LOGGER.debug(f'{ind.nt(1)}file_extension: {file_extension}')

    check_file_format_compatibility(file_extension)

    return json_tools.get_dict_from_file(json_file_path)


def get_skin_influences_from_json(json_file_path):
    skin_data_dict = get_skin_data_dict_from_json(json_file_path)
    return get_skin_data_dict_info(skin_data_dict, 'source')


def get_skin_influences_from_file(file_path):
    # Split the file path into root and extension
    root, extension_with_dot = os.path.splitext(file_path)
    extension = extension_with_dot[1:]
    LOGGER.info(f'extension: {extension}')
    functions = {'xml': get_skin_influences_from_xml,
                 'json': get_skin_influences_from_json}
    function = functions.get(extension)
    LOGGER.info(f'function: {function}')
    skin_influences = function(file_path)
    LOGGER.info(f'skin_influences: {skin_influences}')
    assert isinstance(skin_influences, list), (f'Expected a list, got: '
                                              f'{skin_influences}.')
    return skin_influences


def check_file_format_compatibility(file_format):
    """
    Check given file format and raise an error if given file_format doesn't
    match the maya_Version requirements.
    :param file_format: file extension (string, unicode)
    :rtype: bool
    """
    ind = Indent(0)
    LOGGER.debug(f'{ind.nt()}Checking {file_format} file format compatibility '
                 f'with current maya version...')
    LOGGER.debug(f'{ind.nt(1)}file_format: {file_format}')

    maya_version = scene.maya_version()
    LOGGER.debug(f'{ind.nt(1)}maya_version: {maya_version}')
    if file_format.lower() != 'xml' and maya_version < 2020:
        raise MayaVersionError(f'{file_format} file format for '
                                          f'deformerWeights function is only '
                                          f'supported in Maya version 2020 and '
                                          f'above.\nYour current version of '
                                          f'Maya is: {maya_version}')
    LOGGER.debug(f'{ind.nt(1)}file_format: {file_format} is compatible with '
                 f'maya_version: {maya_version}.')
    return True


def get_skin_data_dict_info(skin_data_dict, info):
    deformer_weight_dict = skin_data_dict.get('deformerWeight')

    if info in ('fileName', 'worldMatrix'):
        header_info_dict = deformer_weight_dict.get('headerInfo')
        return header_info_dict.get(info)
    elif info in ('name', 'group', 'stride', 'size', 'max', 'points'):
        shapes_list = deformer_weight_dict.get('shapes')
        infos = []
        for shape_dict in shapes_list:
            infos.append(shape_dict.get(info))
        return infos
    elif info in (
            'deformer', 'source', 'shape', 'layer', 'defaultValue', 'points'):
        weights_list = deformer_weight_dict.get('weights')
        infos = []
        for weights_dict in weights_list:
            infos.append(weights_dict.get(info))
        return infos


def get_influences_from_skin_data_dict(skin_data_dict):
    sources = get_skin_data_dict_info(skin_data_dict, 'source')
    return sources


def restore_skin(item, file_path, ignore_missing=False):
    """
    Function that imports skin data from a json file onti given item
    """
    ind = Indent(0)
    skin_cluster = get_skin_cluster(item)

    basename = os.path.basename(file_path)
    LOGGER.debug(f'{ind.nt(1)}basename: {basename}')

    file_name, file_extension = os.path.splitext(basename)
    LOGGER.debug(f'{ind.nt(1)}file_name: {file_name}')
    LOGGER.debug(f'{ind.nt(1)}file_extension: {file_extension}')

    skin_influences = get_skin_influences_from_file(file_path)
    # LOGGER.debug(f'{ind.nt(1)}skin_data_dict: {skin_data_dict}')
    # skin_influences = get_influences_from_skin_data_dict(skin_data_dict)
    LOGGER.debug(f'{ind.nt(1)}skin_influences {len(skin_influences)}: '
                 f'{skin_influences}')
    if not skin_cluster:
        skin_cluster = create_skin_cluster(item, skin_influences,
                                           ignore_missing=ignore_missing)

    LOGGER.debug(f'skin_cluster: {skin_cluster}')

    result = import_skin(item, file_path)

    normalize_weights(item, skin_cluster)
    return result


def remap_skin_data(adict, k, suffix='', degree=0, max_value=0):
    """
    :return: remapped skin data dict
    :rtype: dict
    """
    ind = Indent(degree)
    mc.progressWindow(
        edit=True,
        status='Reading Skin Data\'s degree {}'.format(degree),
        maxValue=max_value + len(adict))
    LOGGER.debug(f'{ind.nt()}max_value: {max_value}')

    for key in list(adict.keys()):
        LOGGER.debug('')
        LOGGER.debug(f'{ind.nt()}- key: {key}')
        value = adict.get(key)
        LOGGER.debug(f'{ind.nt(1)}value: (type: {type(value)}) '
                     f'{isinstance(value, dict)}')
        if key == k:
            LOGGER.debug(f'{ind.nt(2)}found a {key} key!')
            # replaced_value = value.replace(*remap)
            replaced_value = f'{value}{suffix}'
            LOGGER.debug(f'{ind.nt(3)}replacing value {value} by '
                         f'{replaced_value}')
            adict[key] = replaced_value
        elif isinstance(value, dict):
            LOGGER.debug(f'{ind.nt(2)}value is a dict, recursively calling '
                         f'function...')
            remap_skin_data(
                value, k, suffix=suffix, degree=degree + 1,
                max_value=max_value + len(value))

        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    remap_skin_data(
                        item, k, suffix=suffix, degree=degree + 1,
                        max_value=max_value + len(item))
        mc.progressWindow(edit=True,
                          progress=mc.progressWindow(q=True, progress=True) + 1)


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

    LOGGER.debug(f'Importing skin_cluster: {skin_cluster}')
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # LOGGER.debug('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    LOGGER.debug(f'file_path: {file_path}')

    dirname = os.path.dirname(file_path)
    LOGGER.debug(f'dirname: {dirname}')
    dirname = files.get_maya_path(dirname)
    LOGGER.debug(f'dirname (fixed): {dirname}')

    basename = os.path.basename(file_path)
    LOGGER.debug(f'basename: {basename}')

    if remap:
        LOGGER.debug('Remaping through new {} file creation'.format(
            SKIN_DATA_EXT))
        if SKIN_DATA_EXT != ext:
            raise RuntimeError(f'Expected a file extention of type \'{ext}\', '
                               f'got \'{SKIN_DATA_EXT}\'')

        basename = basename.replace(f'.{SKIN_DATA_EXT}',
                                    f'_remaped.{SKIN_DATA_EXT}')

        # skin_data_dict = get_skin_data_dict(file_path)
        skin_data_dict = get_skin_data_dict_from_json(file_path)

        mc.progressWindow(title='Remaping Skin Data...', progress=0,
                          status=f'Reading Skin Data\'s degree {0}',
                          maxValue=len(skin_data_dict),
                          isInterruptable=False)

        remap_skin_data(skin_data_dict, 'source', suffix='_glm')

        mc.progressWindow(endProgress=1)

        # add a 'remaped' suffix to the file name to save it to a different
        # location
        remaped_file_path = os.path.join(dirname, basename)
        LOGGER.debug(f'remaped_file_path: {remaped_file_path}')

        json_tools.write_file(skin_data_dict, remaped_file_path,
                              progress_callback=False)

    method = 'index'
    LOGGER.info(f"pm.deformerWeights('{basename}', im=True, "
                 f"deformer={skin_cluster}, format='{ext}', method='{method}', "
                 f"remap='{remap}', path='{dirname}')")

    result = pm.deformerWeights(basename,
                                im=True,
                                deformer=skin_cluster,
                                format=ext.upper(),
                                method=method,
                                remap=remap,
                                path=dirname)

    normalize_weights(item, skin_cluster)
    return result


def export_skin(item, file_path, ext=SKIN_DATA_EXT):
    if not item:
        raise RuntimeError('Cannot export skin from \'{}\'.'.format(item))
    deformers = get_skin_cluster(item)
    LOGGER.debug(f'Exporting deformers: {deformers}')
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # LOGGER.debug('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    LOGGER.debug(f'file_path: {file_path}')

    dirname = os.path.dirname(file_path)
    LOGGER.debug(f'dirname: {dirname}')

    # dirname = dirname.replace('\\', '/')
    # LOGGER.debug('dirname (fixed): {}'.format(dirname))

    check_file_format_compatibility(ext)
    path_tools.prepare_directory(dirname)

    basename = os.path.basename(file_path)
    LOGGER.debug('basename: {}'.format(basename))

    LOGGER.debug(
        'pm.deformerWeights(\'{}\', export=True, deformer={}, format={}, '
        'path=\'{}\')'.format(basename, deformers, ext, dirname))
    export_path = pm.deformerWeights(
        basename,
        export=True,
        deformer=deformers,
        # format=ext,
        path=dirname)
    LOGGER.debug('Exported deformer weights to: {}'.format(
        files.get_windows_path(export_path)))
    return export_path


def get_missing_influences(skin_data):
    """Get a list of every missing influence from a skin data."""
    influences = skin_data.get('influences')
    base_amount = len(influences)
    missing_influences = []
    for influence in influences:
        if not mc.objExists(influence):
            LOGGER.warning(
                "{}- influence: '{}' does not exist in the current scene and "
                "will be ignored.".format(SPACE, influence))
            missing_influences.append(influence)

    # LOGGER.debug(base_amount)
    # LOGGER.debug(len(influences))
    LOGGER.debug(
        'influences ({}/{}): {}'.format(
            len(influences), base_amount, influences))
    for influence in influences:
        LOGGER.debug('{}- {}'.format(SPACE, influence))
    # LOGGER.debug('weights: {}'.format(weights))

    return missing_influences


def update_skin_dict_missing_influences(skin_data, new_influences):
    """Update Skin Dict missing influences."""
    influences = skin_data.get('influences')

    updated_influences = []
    for i, influence in enumerate(influences):
        LOGGER.debug('{}- [{}] {}'.format(SPACE, i, influence))
        updated_influences.append(influence)
        if not mc.objExists(influence):
            LOGGER.warning("{}influence '{}' does not exist!".format(
                SPACE * 2, influence))
            if influence in new_influences:
                new_influence = new_influences.get(influence)
                LOGGER.debug(
                    "{}Found one matching new influence: '{}'".format(
                        SPACE * 3, new_influence))
                if mc.objExists(new_influence):
                    updated_influences[i] = new_influence
                else:
                    raise RuntimeError(
                        "new_influence '{}' meant to replace '{}' does not "
                        "exist either!".format(new_influence, influence))

    if len(updated_influences) != len(influences):
        raise IndexError(
            'updated_influences ({}) and influences ({}) do not have the same '
            'length!'.format(len(updated_influences), len(influences)))

    updated_skin_dict = {}
    for key, value in skin_data.items():
        if key == 'influences':
            updated_skin_dict[key] = updated_influences
        else:
            updated_skin_dict[key] = value

    # LOGGER.debug('updated_skin_dict')
    # pprint.pprint(updated_skin_dict)


# def get_mirror_influences(src_item, dest_item, replace=('l', 'r')):
#     skinCluser = get_skin_cluster(src_item)
#     influences = mc.skinCluer(skinCluser, q=True, inf=True)

#     return [inf.replace() for inf in influences]

# def mirror_skin_item(dest_item, src_item, replace=('l', 'r')):
#     mirror_influences = get_mirror_influences(src_item, replace=replace)
#     mc.skinCluster(
#         mirror_influences, dest_item, tsb=True,
#         name='_'.join([dest_item, 'skinCluster']), **source_dict)[0]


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
    LOGGER.debug('Transferring skin {} -> {}'.format(
        source_geometry, dest_geometry))
    current_task = kbt.get_current_task()

    # skin_export_path = kbt.get_item_skin_export_path_from_task(
    #     source_geometry, current_task)
    # asset_skin_export_path = kbt.get_asset_skin_export_path_from_task(
    #     current_task)
    skin_export_path = path_tools.get_task_skin_file_path(
        source_geometry, task=current_task)

    export_skin(source_geometry, skin_export_path)
    import_skin(dest_geometry, skin_export_path, remap=remap)

def prune_skin_weights(curve, value=0.1):
    source_skin_cluster = get_skin_cluster(curve)
    pm.skinPercent(source_skin_cluster, curve, pruneWeights=value)
