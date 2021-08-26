"""Skin Tools Module."""
import os
import pprint
import logging
import maya.cmds as mc
import pymel.core as pm
import ast
from smks_core.utils.maya import attributes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import skin
from smks_core.utils.maya import shapes
from . import naming

# SKIN_ATTR_NAME = lib.SKIN_ATTR_NAME
naming_convention = naming.DEFAULT_NAMING_CONVENTION
SKIN_ATTR_NAME = naming_convention.get_attr_name('skin')
logging.debug('SKIN_ATTR_NAME: {}'.format(SKIN_ATTR_NAME))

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
    source_skinClusters = skin.get_skin_cluster(source_geo)
    logging.debug("{}source_skinClusters: '{}'...".format(
        SPACE * 2, source_skinClusters))

    if not source_skinClusters:
        raise RuntimeError(
            "No skinCluster could be found from source_geo {}.".format(
                source_geo))

    if len(source_skinClusters) > 1:
        raise RuntimeError(
            "Too much skinCluster were found from source_geo {}.".format(
                source_geo))
    source_skinCluster = source_skinClusters[0]
    logging.debug(
        "{}source_skinCluster: '{}'...".format(
            SPACE * 2, source_skinCluster))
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
    logging.debug(
        "{}Getting destination_skinClusters from destination_geo..."
        .format(SPACE))
    destination_skinClusters = skin.get_skin_cluster(
        destination_geo)
    if not destination_skinClusters:
        # Create a destination_skinCluster if none exists yet -------------
        logging.debug(
            "{}No skinCluster found on destination_geo.".format(SPACE * 2))

        destination_geo_short_name = destination_geo.split('|')[-1]
        new_skinClutser_name = (
            '{}_skinCluster'.format(destination_geo_short_name))
        logging.debug(
            "{}Creating one named {}...".format(
                SPACE * 3, new_skinClutser_name))
        logging.info(
            '{}source_influences: {}'.format(SPACE * 4, source_influences))
        logging.info(
            '{}destination_geo: {}'.format(SPACE * 4, destination_geo))
        logging.info(
            'pm.skinCluster({}, {}, tsb=True, name={}, **{})'.format(
                source_influences, destination_geo, new_skinClutser_name,
                source_dict))
        pm.select(clear=True)
        new_skinCluster = pm.skinCluster(
            source_influences, destination_geo, tsb=True,
            name=new_skinClutser_name, **source_dict)

        destination_skinClusters.append(new_skinCluster)
        logging.debug(
            "{}new_skinCluster: {}".format(SPACE * 4, new_skinCluster))
        # -----------------------------------------------------------------

    logging.info(
        "{}destination_skinClusters ({}): '{}'..."
        .format(
            SPACE * 2,
            len(destination_skinClusters), destination_skinClusters))

    if not destination_skinClusters:
        raise RuntimeError(
            "No skinCluster could be created in destination_geo {}."
            .format(destination_geo))
    # ---------------------------------------------------------------------

    for destination_skinCluster in destination_skinClusters:
        logging.info(
            "{}Checking the amount of influences on each skinCluster ..."
            .format(SPACE * 3))
        logging.info("{}destination_skinCluster: '{}'...".format(
            SPACE * 2, destination_skinCluster))
        destination_influences = pm.skinCluster(
            destination_skinCluster, q=True, inf=True)
        logging.debug(
            "{}destination_influences ({}): "
            .format(SPACE * 4, len(destination_influences)))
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

    skin_data = skin.get_skin_data(geometry)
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
def restore_skin(geometry, skin_backup, new_influences=[]):
    """Restore skin data from a skin_backup item onto given geometry."""
    skin_data = get_skin_dict(skin_backup)
    updated_skin_dict = update_skin_dict_missing_influences(
        skin_data, new_influences)
    skin.set_skin_data(geometry, updated_skin_dict)
    # return True


# def import_skin_old(item, stored_skin_file_path):
#     """Import a specific item's skin data from an external sfile."""
#     logging.info('looking for file at: {}'.format(stored_skin_file_path))
#     if not os.path.isfile(stored_skin_file_path):
#         raise RuntimeError('Skin data file not found.')

#     if not mc.objExists(item):
#         raise RuntimeError('No item nammed {} exists in the scene.'.format(
#             item))

#     namespace = 'skin'
#     while mc.objExists(namespace):
#         logging.info("Something nammed '{}' already exists.".format(namespace))
#         namespace += '_tmp'
#         logging.info("{}Using namespace: '{}'.".format(SPACE, namespace))
#     if mc.objExists(namespace):
#         raise RuntimeError(
#             'An item nammed {} already exists'.format(namespace))
#     mc.file(stored_skin_file_path, i=True, namespace=namespace)

#     # Restore skin on body_msh from latest skin backup
#     namespace_content = mc.namespaceInfo(
#         namespace, listNamespace=True)
#     if not namespace_content:
#         raise RuntimeError('Namespace {} is empty.'.format(namespace))

#     namespace_transforms = mc.ls(namespace_content, et='transform')
#     if not namespace_transforms:
#         raise RuntimeError('No transform found from namespace {}.'.format(
#             namespace))

#     if len(namespace_transforms) > 1:
#         raise RuntimeError(
#             'More than 1 transform found from namespace {}.'.format(namespace))

#     skin_backup = namespace_transforms[0]

#     if not mc.objExists(skin_backup):
#         raise RuntimeError('No skin_backup {}.'.format(skin_backup))

#     logging.debug(
#         "Restoring skin on item '{}' from skin_backup '{}'..."
#         .format(item, skin_backup))

#     # if restore_skin(item, skin_backup):
#     #     scene.delete_namespace(namespace)
#     #     return True
#     # else:
#     #     return False
#     restore_skin(item, skin_backup)
#     scene.delete_namespace(namespace)

def import_skin(item, file_path):
    deformers = skin.get_skin_cluster(item)
    logging.info('Exporting deformers: {}'.format(deformers))
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # logging.info('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    logging.info('file_path: {}'.format(file_path))

    dirname = os.path.dirname(file_path)
    logging.info('dirname: {}'.format(dirname))

    basename = os.path.basename(file_path)
    logging.info('basename: {}'.format(basename))

    result = pm.deformerWeights(
        basename,
        im=True,
        deformer=deformers,
        format="XML",
        path=dirname)
    return result


# def export_skin_old(
#         item, store_destination_skin_file_path):
#     """Export item's skin data into an external dedicated file."""
#     logging.debug("Storing item '{}' Weights...".format(item))
#     skin_backup = store_skin(item)
#     logging.debug('skin_backup: {}'.format(skin_backup))
#     if not skin_backup:
#         raise RuntimeError('Skin Export Failed.')
#     logging.debug('Successfully created skin_backup: {}'.format(skin_backup))

#     logging.debug(
#         'Saving skin_backup into file: {}...'
#         .format(store_destination_skin_file_path))

#     mc.select(skin_backup, replace=True)
#     dirname = os.path.split(store_destination_skin_file_path)[0]
#     basename = os.path.basename(store_destination_skin_file_path)
#     logging.debug('dirname: {}'.format(dirname))
#     logging.debug('basename: {}'.format(basename))
#     if not os.path.exists(dirname):
#         os.makedirs(dirname)
#     mc.file(
#         store_destination_skin_file_path, force=True, options='v=0',
#         type='mayaAscii', preserveReferences=True, exportSelected=True)

#     return skin_backup


def export_skin(item, file_path):
    deformers = skin.get_skin_cluster(item)
    logging.info('Exporting deformers: {}'.format(deformers))
    # file_name = '{}.xml'.format(item.shortName(stripNamespace=True))
    # logging.info('file_name: {}'.format(file_name))
    # file_path = '.'.join([file_path, ext])
    logging.info('file_path: {}'.format(file_path))

    dirname = os.path.dirname(file_path)
    logging.info('dirname: {}'.format(dirname))

    basename = os.path.basename(file_path)
    logging.info('basename: {}'.format(basename))

    result = pm.deformerWeights(
        basename,
        export=True,
        deformer=deformers,
        format="XML",
        path=dirname)
    return result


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
#     skinCluser = skin.get_skin_cluster(src_item)
#     influences = mc.skinCluer(skinCluser, q=True, inf=True)

#     return [inf.replace() for inf in influences]

# def mirror_skin_item(dest_item, src_item, replace=('l', 'r')):
#     mirror_influences = get_mirror_influences(src_item, replace=replace)
#     mc.skinCluster(
#         mirror_influences, dest_item, tsb=True,
#         name='_'.join([dest_item, 'skinCluster']), **source_dict)[0]
