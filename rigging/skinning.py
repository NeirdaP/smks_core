"""Skin Tools Module."""
import os
import pprint
import logging
import maya.cmds as mc
import pymel.core as pm
import ast
from smks_core.utils.python import json_tools
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import files
from smks_core.utils.maya import scene
from smks_core.utils.maya import shapes
from smks_core.utils.maya import skinning
from smks_core.rigging import exceptions
from smks_core.rigging import naming
from smks_core.pipe import kabaret_tools as kbt
from smks_core.pipe import path_tools
from smks_core.pipe import lib

# SKIN_ATTR_NAME = lib.SKIN_ATTR_NAME
naming_convention = naming.DEFAULT_NAMING_CONVENTION
SKIN_ATTR_NAME = naming_convention.get_attr_name('skin')
logging.debug('SKIN_ATTR_NAME: {}'.format(SKIN_ATTR_NAME))
SKIN_DATA_EXT = str(lib.SKIN_DATA_EXT)

SPACE = ' ' * 4
BALISE = '-' * 80


@decorators.undoable
def copy_skin(
        source_geo, destination_geo, component_selection=[], mirror=None):
    """
    Copy Skin form source geometry to destination geometry.
    :param source_geo: Skinned geometry
    :paran destination_geo: Geometry to copy skin weights onto
    :param component_selection: Destination Geometry Components to copy skin
    weights onto (Optionnal)
    :param mirror: Tuple or List of (search, replace) strings
    :return: None
    """
    logging.debug(BALISE)
    logging.debug('Copying skin...')

    # Checking source_geo -------------------------------------------------
    if not pm.objExists(source_geo):
        raise RuntimeError("{}source_geo '{}' doesn't exist".format(
            SPACE, source_geo))
    logging.debug('{}source_geo: {}'.format(SPACE, source_geo))
    # ---------------------------------------------------------------------

    # Checking destination_geo --------------------------------------------
    if not pm.objExists(destination_geo):
        raise RuntimeError(
            "{}destination_geo '{}' doesn't exist"
            .format(SPACE, destination_geo))
    logging.debug('{}destination_geo: {}'.format(SPACE, destination_geo))
    # ---------------------------------------------------------------------

    # Getting source skinCluster ------------------------------------------
    logging.debug(BALISE)
    logging.debug("{}Getting source_skinCluster from source_geo...".format(
        SPACE))
    source_skinCluster = skinning.get_skin_cluster(source_geo)
    logging.debug("{}source_skinCluster: '{}'...".format(
        SPACE * 2, source_skinCluster))

    if source_skinCluster is None:
        raise RuntimeError(
            "No skinCluster could be found from source_geo {}.".format(
                source_geo))
    # ---------------------------------------------------------------------

    # Getting source influences -------------------------------------------
    logging.debug(BALISE)
    logging.debug(
        "{}Checking the amount of influences from source_skinCluster..."
        .format(SPACE * 3))
    # source_influences = mc.skinCluster(
    #     source_skinCluster, q=True, inf=True)

    # if source_influences:
    #     for source_influence in source_influences:
    #         logging.debug('{}{}'.format(SPACE * 5, source_influence))
    # ---------------------------------------------------------------------

    # Getting source maximumInfluences ------------------------------------
    source_dict = {}
    parameters = ('influence', 'obeyMaxInfluences', 'maximumInfluences')
    for key in parameters:
        logging.debug(
            "{}Getting the {} parameter from source_skinCluster...".format(
                SPACE * 3, key))
        source_dict[key] = pm.skinCluster(
            source_skinCluster, **{'query': True, key: True})

    # Extract (and remove) influences from source_dict
    source_influences = source_dict.get('influence')
    logging.debug(
        "{}source_influences ({}): ".format(
            SPACE * 4, len(source_influences)))
    source_dict.pop('influence', None)

    if mirror:
        search, replace = mirror
        for i, influence in enumerate(source_influences):
            influence_parts = influence.split('_')
            for p, part in enumerate(influence_parts):
                if part == search:
                    influence_parts[p] = part.replace(search, replace)
            mirror_influence = '_'.join(influence_parts)

            if pm.objExists(mirror_influence):
                logging.debug(
                    '{}Found matching mirror influence that exists: {}'
                    .format(SPACE * 5, mirror_influence))
                source_influences[i] = mirror_influence
        logging.debug(
            "{}source_influences (after mirror) ({}): ".format(
                SPACE * 4, len(source_influences)))

    logging.debug(
        "{}source_dict ({}): ".format(SPACE * 4, len(source_dict)))
    pprint.pprint(source_dict)
    # ---------------------------------------------------------------------

    # Getting destination_skinCluster -------------------------------------
    logging.info(
        "{}Getting destination_skinClusters from destination_geo...".format(
            SPACE))
    destination_skinCluster = skinning.get_skin_cluster(destination_geo)
    if destination_skinCluster is None:
        # Create a destination_skinCluster if none exists yet -------------
        logging.info(
            "{}No skinCluster found on destination_geo.".format(SPACE * 2))

        # destination_geo_short_name = destination_geo.split('|')[-1]
        logging.info('{}Creating new skin_cluster...'.format(SPACE * 3))
        destination_skinCluster = skinning.create_skin_cluster(
            destination_geo, source_influences)
        logging.info('{}destination_skinCluster: {}'.format(
            SPACE * 4, destination_skinCluster))
        # -----------------------------------------------------------------

    logging.info("{}destination_skinCluster: '{}'...".format(
        SPACE * 2, destination_skinCluster))

    if not destination_skinCluster:
        raise RuntimeError(
            "No skinCluster could be created in destination_geo {}."
            .format(destination_geo))
    # ---------------------------------------------------------------------

    logging.info(
        "{}Checking the amount of influences on each skinCluster ..."
        .format(SPACE * 3))
    logging.info("{}destination_skinCluster: '{}'...".format(
        SPACE * 2, destination_skinCluster))
    destination_influences = pm.skinCluster(
        destination_skinCluster, q=True, inf=True)
    logging.debug("{}destination_influences ({}): ".format(
        SPACE * 4, len(destination_influences)))
    for destination_influence in destination_influences:
        logging.debug('{}{}'.format(SPACE * 5, destination_influence))
    # -----------------------------------------------------------------

    # Getting destination influences -------------------------------
    for source_influence in source_influences:
        if source_influence not in destination_influences:
            logging.debug(
                "{}Adding missing influence {} to skinCluster {}..."
                .format(
                    SPACE * 5, source_influence,
                    destination_skinCluster))

            pm.skinCluster(
                destination_skinCluster, edit=True, lockWeights=True,
                weight=0, addInfluence=source_influence)
    # -----------------------------------------------------------------

    # Getting destination maximumInfluences ---------------------------
    logging.debug(
        "{}Getting the maximumInfluences parameter from "
        "destination_skinCluster...".format(SPACE * 3))
    dest_max_influences = pm.skinCluster(
        destination_skinCluster, query=True, maximumInfluences=True)
    logging.debug(
        "{}dest_max_influences: {}"
        .format(SPACE * 4, dest_max_influences))

    # -----------------------------------------------------------------

    # Updating max influences if needed -------------------------------
    if source_dict.get('obeyMaxInfluences', False):
        source_max_influences = source_dict.get('maximumInfluences', 0)
        if source_max_influences > dest_max_influences:
            logging.debug(
                "{}source_max_influences: {}"
                .format(SPACE * 4, source_max_influences))
            logging.debug(
                "{}Increasing dest_max_influences ({}) to match higher"
                " value ({}) from source_max_influences..."
                .format(
                    SPACE * 5,
                    dest_max_influences, source_max_influences))
            pm.skinCluster(
                destination_skinCluster, edit=True,
                maximumInfluences=source_max_influences)
    # -----------------------------------------------------------------

    # Copying skinWeights from source to destination skinCluster ------
    logging.debug(
        "{}Updating destination_skinCluster ({}) weights from "
        "source_skinCluster ({})..."
        .format(
            SPACE * 3, destination_skinCluster, source_skinCluster))
    if mirror:
        if mirror == ('l', 'r'):
            mirrorInverse = True
        elif mirror == ('r', 'l'):
            mirrorInverse = False
        else:
            raise RuntimeError(
                'Unrecognized mirror tuple {}'.format(mirror))
        logging.info('Copying skinWeights in mirror mode...')
        pm.copySkinWeights(
            ss=source_skinCluster,
            ds=destination_skinCluster,
            mirrorMode='YZ',
            mirrorInverse=mirrorInverse,
            surfaceAssociation='closestPoint',
            influenceAssociation=('closestJoint', 'oneToOne'))
    else:
        if component_selection:
            current_selection = pm.ls(sl=True)
            logging.debug(
                "{}Selecting source_geo ({}) and "
                "component_selection ({})..."
                .format(
                    SPACE * 3, source_geo, component_selection))
            pm.select(source_geo, component_selection, replace=True)
            logging.debug(
                "{}Copying skin weights from selection..."
                .format(
                    SPACE * 3,
                    source_skinCluster, destination_skinCluster))
            logging.info('Copying skinWeights...')
            pm.copySkinWeights(
                noMirror=True,
                surfaceAssociation='closestPoint',
                influenceAssociation=("oneToOne", "name"),
                # sourceSkin=source_skinCluster,
                # destinationSkin=destination_skinCluster
            )
            pm.select(current_selection, replace=True)
        else:
            logging.debug(
                "{}Copying skin weights from source_skinCluster ({}) "
                "to destination_skinCluster ({})".format(
                    SPACE * 3,
                    source_skinCluster, destination_skinCluster))
            pm.copySkinWeights(
                noMirror=True,
                surfaceAssociation='closestPoint',
                influenceAssociation=("oneToOne", "name"),
                sourceSkin=source_skinCluster,
                destinationSkin=destination_skinCluster)
    # -----------------------------------------------------------------


@decorators.undoable
def copy_skin_vertices(source_geo, destination_items):
    """
    Copy Skin Influences from a source geometry, on just a few components.
    """
    destination_components = shapes.get_atomic_components(destination_items)
    destination_geos = {}
    logging.debug('destination_components:')
    for component in destination_components:
        logging.debug('{}- {}'.format(SPACE, component))
        geometry_name = component.split('.')[0]
        if geometry_name not in destination_geos:
            destination_geos[geometry_name] = []
        destination_geos[geometry_name].append(component)

    # pprint.pprint(destination_geos)

    for geo, components in destination_geos.iteritems():
        copy_skin(source_geo, geo, component_selection=components)


def get_skin_dict(skin_backup):
    """Get skin Dict from skin backup."""
    logging.info('skin_backup: {}'.format(skin_backup))

    skin_data = mc.getAttr('.'.join([skin_backup, SKIN_ATTR_NAME]))
    logging.debug('skin_data: {}'.format(skin_data))

    skin_data = ast.literal_eval(skin_data)
    # skin_data = dict(skin_data)
    logging.debug('skin_data: {}'.format(skin_data))
    return skin_data


def set_skin_dict(skin_backup, value):
    """Set Skin dict as new string attribute's value."""
    return attributes.add_attr(
        skin_backup, 'string', ln=SKIN_ATTR_NAME, dv=value)


def store_skin(geometry):
    """Store geometry's skin data."""
    logging.debug('geometry: {}'.format(geometry))

    skin_data = skinning.get_skin_data(geometry)
    logging.debug('skin_data: {}'.format(skin_data))

    nice_name = geometry
    for separator in '|:':
        nice_name = nice_name.split(separator)[-1]
    logging.debug('nice_name: {}'.format(nice_name))

    skin_backup = mc.createNode(
        'transform', name='{}_skin_data'.format(nice_name))
    logging.debug(skin_backup)

    set_skin_dict(skin_backup, skin_data)
    return skin_backup


@decorators.undoable
def restore_skin_old(geometry, skin_backup, new_influences=[]):
    """Restore skin data from a skin_backup item onto given geometry."""
    skin_data = get_skin_dict(skin_backup)
    updated_skin_dict = update_skin_dict_missing_influences(
        skin_data, new_influences)
    skinning.set_skin_data(geometry, updated_skin_dict)
    # return True


def get_skin_data_dict(file_path):
    """
    Get a dict from json file at given file_path
    """
    logging.info('Getting skin_data_dict from file_path: {}'.format(file_path))

    basename = os.path.basename(file_path)
    logging.info('{}basename: {}'.format(SPACE, basename))

    file_name, file_extention = os.path.splitext(basename)
    logging.info('{}file_name: {}'.format(SPACE, file_name))
    logging.info('{}file_extention: {}'.format(SPACE, file_extention))

    check_file_format_compatibility(file_extention)

    return json_tools.get_dict_from_file(file_path)


def check_file_format_compatibility(file_format):
    """
    Check given file format and raise an error if given file_format doesn't
    match the maya_Version requirements.
    :param file_format: file extention (string, unicode)
    :rtype: bool
    """
    logging.info(
        'Checking {} file format compatibiliy with current maya version...'
        .format(file_format))
    logging.info('{}file_format: {}'.format(SPACE, file_format))

    maya_version = scene.maya_version()
    logging.info('{}maya_version: {}'.format(SPACE, maya_version))
    if file_format not in ('xml', 'XML') and maya_version < 2020:
        raise exceptions.MayaVersionError(
            '{} file format for deformerWeights function is only supported in '
            'Maya version 2020 and above.\nYour current version of Maya is: {}'
            .format(file_format, maya_version))
    logging.info('{}file_format: {} is compatible with maya_version {}'.format(
        SPACE, file_format, maya_version))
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


def restore_skin(item, file_path):

    skin_cluster = skinning.get_skin_cluster(item)

    basename = os.path.basename(file_path)
    logging.info('{}basename: {}'.format(SPACE, basename))

    file_name, file_extention = os.path.splitext(basename)
    logging.info('{}file_name: {}'.format(SPACE, file_name))
    logging.info('{}file_extention: {}'.format(SPACE, file_extention))

    # if file_extention in ('xml', 'XML') & maya_version < 2020:
    #     raise exceptions.MayaVersionError(
    #         '{} file format is only supported on Maya version 2020 and above. '
    #         'Your current Maya version is: {}'.format(
    #             file_extention, maya_version))

    skin_data_dict = get_skin_data_dict(file_path)
    logging.info('skin_data_dict: {}'.format(skin_data_dict))
    skin_influences = get_influences_from_skin_data_dict(skin_data_dict)
    logging.info('skin_influences {}: {}'.format(
        len(skin_influences), skin_influences))

    if not skin_cluster:
        skin_cluster = skinning.create_skin_cluster(item, skin_influences)
    logging.info('skin_cluster: {}'.format(skin_cluster))

    result = import_skin(item, file_path)

    skinning.normalize_weights(item, skin_cluster)

    return result


def remap_skin_data(adict, k, suffix='', degree=0, max_value=0):
    """
    :return: remaped skin data dict
    :rtype: dict
    """
    mc.progressWindow(
        edit=True,
        status='Reading Skin Data\'s degree {}'.format(degree),
        maxValue=max_value + len(adict))
    logging.debug('{}max_value: {}'.format(SPACE * degree, max_value))

    for key in adict.keys():
        logging.debug('')
        logging.debug('{}- key: {}'.format(SPACE * degree, key))
        value = adict.get(key)
        logging.debug('{}value: (type: {}) {}'.format(
            SPACE * (1 + degree), type(value), isinstance(value, dict)))
        if key == k:
            logging.debug('{}found a {} key!'.format(
                SPACE * (2 + degree), key))
            # replaced_value = value.replace(*remap)
            replaced_value = '{}{}'.format(value, suffix)
            logging.debug('{}replacing value {} by {}'.format(
                SPACE * (3 + degree), value, replaced_value))
            adict[key] = replaced_value
        elif isinstance(value, dict):
            logging.debug(
                '{}value is a dict, recursively calling function...'.format(
                    SPACE * (2 + degree)))
            remap_skin_data(
                value, k, suffix=suffix, degree=degree + 1,
                max_value=max_value + len(value))

        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    remap_skin_data(
                        item, k, suffix=suffix, degree=degree + 1,
                        max_value=max_value + len(item))
        mc.progressWindow(
            edit=True, progress=mc.progressWindow(q=True, progress=True) + 1)


def import_skin(item, file_path, ext=SKIN_DATA_EXT, remap=None):
    """
    Import skin weight on selected item
    :param item: maya deformable item
    """
    skin_cluster = skinning.get_skin_cluster(item)
    if not skin_cluster:
        raise exceptions.HistoryError('Given item has no skinCluster input.')

    logging.info('Importing skin_cluster: {}'.format(skin_cluster))
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # logging.info('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    logging.info('file_path: {}'.format(file_path))

    dirname = os.path.dirname(file_path)
    logging.info('dirname: {}'.format(dirname))
    dirname = files.get_maya_path(dirname)
    logging.info('dirname (fixed): {}'.format(dirname))

    basename = os.path.basename(file_path)
    logging.info('basename: {}'.format(basename))

    if remap:
        logging.info('Remaping through new {} file creation'.format(
            SKIN_DATA_EXT))
        if SKIN_DATA_EXT != ext:
            raise RuntimeError(
                'Expected a file extention of type \'{}\', got \'{}\''.format(
                    ext, SKIN_DATA_EXT))

        basename = basename.replace(
            '.{}'.format(SKIN_DATA_EXT), '_remaped.{}'.format(SKIN_DATA_EXT))
        logging.info('basename (remaped): {}'.format(basename))

        skin_data_dict = get_skin_data_dict(file_path)

        mc.progressWindow(
            title='Remaping Skin Data...', progress=0,
            status='Reading Skin Data\'s degree {}'.format(0),
            maxValue=len(skin_data_dict),
            isInterruptable=False)

        remap_skin_data(skin_data_dict, 'source', suffix='_glm')

        mc.progressWindow(endProgress=1)

        # add a 'remaped' suffix to the file name to save it to a different
        # location
        remaped_file_path = os.path.join(dirname, basename)
        logging.info('remaped_file_path: {}'.format(remaped_file_path))

        json_tools.write_file(
            skin_data_dict, remaped_file_path, progress_callback=False)

    logging.info(
        "pm.deformerWeights('{}', im=True, deformer={}, format='{}', "
        "remap='{}', path='{}')".format(
            basename, skin_cluster, ext, remap, dirname))

    result = pm.deformerWeights(
        basename,
        im=True,
        deformer=skin_cluster,
        # format=ext,
        # remap=remap,
        path=dirname)

    skinning.normalize_weights(item, skin_cluster)
    return result


def export_skin(item, file_path, ext=SKIN_DATA_EXT):
    if not item:
        raise RuntimeError('Cannot export skin from \'{}\'.'.format(item))
    deformers = skinning.get_skin_cluster(item)
    logging.info('Exporting deformers: {}'.format(deformers))
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # logging.info('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    logging.info('file_path: {}'.format(file_path))

    dirname = os.path.dirname(file_path)
    logging.info('dirname: {}'.format(dirname))

    # dirname = dirname.replace('\\', '/')
    # logging.info('dirname (fixed): {}'.format(dirname))

    check_file_format_compatibility(ext)
    path_tools.prepare_directory(dirname)

    basename = os.path.basename(file_path)
    logging.info('basename: {}'.format(basename))

    logging.info(
        'pm.deformerWeights(\'{}\', export=True, deformer={}, format={}, '
        'path=\'{}\')'.format(basename, deformers, ext, dirname))
    export_path = pm.deformerWeights(
        basename,
        export=True,
        deformer=deformers,
        # format=ext,
        path=dirname)
    logging.info('Exported deformer weights to: {}'.format(
        files.get_windows_path(export_path)))
    return export_path


def get_missing_influences(skin_data):
    """Get a list of every missing influence from a skin data."""
    influences = skin_data.get('influences')
    base_amount = len(influences)
    missing_influences = []
    for influence in influences:
        if not mc.objExists(influence):
            logging.warning(
                "{}- influence: '{}' does not exist in the current scene and "
                "will be ignored.".format(SPACE, influence))
            missing_influences.append(influence)

    # logging.debug(base_amount)
    # logging.debug(len(influences))
    logging.debug(
        'influences ({}/{}): {}'.format(
            len(influences), base_amount, influences))
    for influence in influences:
        logging.debug('{}- {}'.format(SPACE, influence))
    # logging.debug('weights: {}'.format(weights))

    return missing_influences


def update_skin_dict_missing_influences(skin_data, new_influences):
    """Update Skin Dict missing influences."""
    influences = skin_data.get('influences')

    updated_influences = []
    for i, influence in enumerate(influences):
        logging.debug('{}- [{}] {}'.format(SPACE, i, influence))
        updated_influences.append(influence)
        if not mc.objExists(influence):
            logging.warning("{}influence '{}' does not exist!".format(
                SPACE * 2, influence))
            if influence in new_influences:
                new_influence = new_influences.get(influence)
                logging.debug(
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
    for key, value in skin_data.iteritems():
        if key == 'influences':
            updated_skin_dict[key] = updated_influences
        else:
            updated_skin_dict[key] = value

    # logging.debug('updated_skin_dict')
    # pprint.pprint(updated_skin_dict)


# def get_mirror_influences(src_item, dest_item, replace=('l', 'r')):
#     skinCluser = skinning.get_skin_cluster(src_item)
#     influences = mc.skinCluer(skinCluser, q=True, inf=True)

#     return [inf.replace() for inf in influences]

# def mirror_skin_item(dest_item, src_item, replace=('l', 'r')):
#     mirror_influences = get_mirror_influences(src_item, replace=replace)
#     mc.skinCluster(
#         mirror_influences, dest_item, tsb=True,
#         name='_'.join([dest_item, 'skinCluster']), **source_dict)[0]


def transfert_skin(source_geometry, dest_geometry, remap='.*;$1_glm'):
    """
    transfert skin weights from soucre_geometry to dest_geometry
    :param source_geometry: maya geometry deformed by a skinCluster
    :param dest _geometry: maya geometry that already has a skinCluster on it
    """
    logging.info('Transferring skin {} -> {}'.format(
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
