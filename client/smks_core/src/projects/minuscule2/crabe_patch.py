import maya.cmds
import maya.mel

import pprint

import supa.lib.py_tools.debug_lib as dg


def get_geometry_deformers(geometry):
    '''
    Function that returns every deformer affecting given geometry
    '''

    debug = 1
    if not maya.cmds.objExists(geometry):
        print("Geometry doesn't exist.")
        return []

    related_deformers = []

    LOGGER.info(2, debug, 'geometry: {}'.format(geometry))

    LOGGER.info(2, debug, 'Looking for related_deformers...')
    related_deformers = maya.mel.eval(
        "findRelatedDeformer {};".format(geometry))
    dg.dlPrint(2, debug, 'related_deformers', related_deformers)

    return related_deformers


def get_geometries_skin_clusters(geometries=None):
    '''
    function that returns a list of skinClusters affecting given geometries
    '''
    debug = 1

    skin_clusters = []
    for geometry in geometries:
        LOGGER.info(2, debug, 'geometry: {}'.format(geometry))

        LOGGER.info(2, debug, 'Looking for related_deformers...')
        related_deformers = get_geometry_deformers(geometry)
        dg.dlPrint(2, debug, 'related_deformers', related_deformers)

        LOGGER.info(2, debug, 'Looking for skinCluster in related_deformers...')
        found_skin_clusters = maya.cmds.ls(
            related_deformers, typ='skinCluster')
        dg.dlPrint(2, debug, 'found_skin_clusters', found_skin_clusters)

        for found_skin_cluster in found_skin_clusters:
            skin_clusters.append(found_skin_cluster)

    dg.dlPrint(1, debug, "skinClusters", skin_clusters)

    return skin_clusters


def disable_skin_clusters(skin_clusters=None):
    '''
    function that disables every given skinCluster
    '''
    debug = 1

    if not skin_clusters:
        print("Please specify some skin_clusters to disable.")

    for skin_cluster in skin_clusters:
        # Turn on move mode
        LOGGER.info(
            2, debug, "Turning move mode on on skin_cluster '{}'..."
            .format(skin_cluster))
        maya.mel.eval(
            "skinCluster -e -moveJointsMode 1 {};".format(skin_cluster))


def enable_skin_clusters(skin_clusters=None):
    '''
    function that enables every given skinCluster
    '''
    debug = 1

    if not skin_clusters:
        print("Please specify some skin_clusters to enable.")

    for skin_cluster in skin_clusters:
        # Turn off move mode
        LOGGER.info(
            2, debug, "Turning move mode off on skin_cluster '{}'..."
            .format(skin_cluster))

        maya.mel.eval(
            "skinCluster -e -moveJointsMode 0 {};".format(skin_cluster))


def disable_geometries_skin_clusters(geometries=None):
    '''
    function that disables every skinCluster affecting given geometries
    '''
    debug = 1

    if not geometries:
        print("Please specify some geometries.")

    skin_clusters = get_geometries_skin_clusters(geometries=geometries)
    dg.dlPrint(1, debug, 'skin_clusters', skin_clusters)

    disable_skin_clusters(skin_clusters=skin_clusters)


def enable_geometries_skin_clusters(geometries=None):
    '''
    function that enables every skinCluster affecting given geometries
    '''
    debug = 1

    skin_clusters = get_geometries_skin_clusters(geometries=geometries)
    dg.dlPrint(1, debug, 'skin_clusters', skin_clusters)

    enable_skin_clusters(skin_clusters=skin_clusters)


def run():
    debug = 1

    LOGGER.info(1, debug, 'running...')

    maya.cmds.undoInfo(openChunk=True)

    # Switches ----------------------------------------------------------------
    switches = maya.cmds.ls('?_leg?_switch_anim', sn=True)
    dg.dlPrint(1, debug, 'switches', switches)

    # ribbon1_first_anim_nulls ------------------------------------------------
    ribbon1_first_anim_nulls = maya.cmds.ls(
        '?_leg?_ribbon1_first_anim_null', sn=True)
    dg.dlPrint(1, debug, 'ribbon1_first_anim_nulls', ribbon1_first_anim_nulls)

    # Geometries---------------------------------------------------------------
    LOGGER.info(1, debug, 'Getting geometries...')
    cartilage_geometries = maya.cmds.ls('C_cartilages_geo', sn=True)
    paw_geometries = maya.cmds.ls('?_patteA?_geo', sn=True)

    geometries = cartilage_geometries + paw_geometries
    dg.dlPrint(1, debug, 'geometries', geometries)

    LOGGER.info(1, debug, 'Looking for skinClusters from geometries...')
    skin_clusters = get_geometries_skin_clusters(geometries)

    # Disable skin_clusters ---------------------------------------------------
    disable_skin_clusters(skin_clusters=skin_clusters)

    for switch, ribbon1_first_anim_null in \
            zip(switches, ribbon1_first_anim_nulls):

        LOGGER.info(2, debug, 'switch: {}'.format(switch))
        LOGGER.info(
            2, debug, 'ribbon1_first_anim_null: {}'
            .format(ribbon1_first_anim_null))

        # Get Side from switch name -------------------------------------------
        name_parts = switch.split('_')
        side = name_parts[0]
        limb = name_parts[1]

        # Activate auto Hide --------------------------------------------------
        auto_hide_attr = ('{}.autoHide'.format(switch))
        LOGGER.info(2, debug, 'auto_hide_attr: {}'.format(auto_hide_attr))

        ik_attr = ('{}.ik'.format(switch))
        LOGGER.info(2, debug, 'ik_attr: {}'.format(ik_attr))

        if side in ['l', 'r']:
            maya.cmds.setAttr(auto_hide_attr, 1)
            maya.cmds.setAttr(ik_attr, 1)

            if side == 'l':
                offset = 180

            elif side == 'r':
                offset = 90

                if limb in ('leg3', 'leg4'):
                    offset = -90

            ribbon_constraint_attr = (
                '{}_parentConstraint1.target[0].targetOffsetRotateX'
                .format(ribbon1_first_anim_null))
            maya.cmds.setAttr(ribbon_constraint_attr, offset)

            # moving up_null
            up_nulls = maya.cmds.ls('r_leg?_2_skin_up_null1', sn=True)
            for up_null in up_nulls:
                x_value = 0
                y_value = 0
                if up_null in (up_nulls[0], up_nulls[1]):
                    y_value = -8
                    if up_null == up_nulls[0]:
                        x_value = 35
                elif up_null in (up_nulls[2], up_nulls[3]):
                    y_value = 8
                else:
                    raise "Unexpected up_null '{}'".format(up_null)

                maya.cmds.move(
                    x_value, y_value, 0, up_null,
                    relative=True,
                    objectSpace=True,
                    worldSpaceDistance=True)

        LOGGER.info(2, debug, '\n')

    # Re-enable skin_clusters -------------------------------------------------
    enable_skin_clusters(skin_clusters=skin_clusters)

    maya.cmds.undoInfo(closeChunk=True)
