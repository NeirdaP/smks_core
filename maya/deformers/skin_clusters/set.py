from maya import cmds as mc, cmds, mel
from pymel import core as pm
from pymel.core.nodetypes import SkinCluster
import maya.api.OpenMaya as om

from smks_core.logging import LOGGER
from smks_core.maya.pymel_tools import get_pymel_item
from smks_core.python.time import measure_elapsed_time


def add_influences_to_skin_cluster(skin_cluster: SkinCluster, influences:list):
    for influence in influences:
        pm.skinCluster(skin_cluster, edit=True, addInfluence=influence,
                       dropoffRate=4, lockWeights=True, weight=0)
        pm.skinCluster(skin_cluster, edit=True, influence=influence,
                       lockWeights=False)

@measure_elapsed_time
def set_skin_cluster_weights(item: object, influences: list,
                             vertices_weights: list, skin_cluster: object):
    """

    Args:
        item (pm.nt.Transform): item that the skinCluster deforms
        influences (list):
        vertices_weights (list): list of vertices weights (based on
        influences indices)
        tuples.
        skin_cluster (pm.nt.SkinCluster):

    Returns:

    """
    def get_status(progress):
        return (f'Setting skin weights\nitem: {item}\nskinCluster: '
                f'{skin_cluster}\nvertex: {progress}')

    mc.progressWindow(title=f'Setting Skin Cluster Weights...',
                      progress=0, status=get_status(0),
                      maxValue=len(vertices_weights), isInterruptable=False)
    item = get_pymel_item(item)
    shape = item.getShape(noIntermediate=True)
    for v, vertex_weights in enumerate(vertices_weights):
        if not vertex_weights:
            continue
        mc.progressWindow(edit=True, progress=v, status=get_status(v))
        assert v >= 0,f'Expected vertex index, got: {v}'
        vertex = shape.vtx[v]
        transform_values = [(i, w) for w, i in zip(vertex_weights, influences)]
        pm.skinPercent(skin_cluster, vertex, transformValue=transform_values)
    normalize_weights(item, skin_cluster)
    mc.progressWindow(endProgress=True)


def set_skin_cluster_weights_faster(item: object, influences: list,
                                    vertices_weights: list,
                                    skin_cluster: object):
    """
    Set skinCluster weights using OpenMaya api 2.0
    Credits: Ben Morgan
    Source: https://benmorgan.artstation.com/blog/72rD/maya-python-api-getting-setting-skin-weights

    Returns:

    """
    # storing original selection in a MSelectionList object so that we can
    # reset the selection to that at the very end. This helps keep the user's
    # workflow (generally mine) less interrupted by constant object/component
    # level switching.
    original_sel = om.MSelectionList()
    om.MGlobal.getActiveSelectionList(original_sel)


    # handy maya.cmds function to quickly convert our selections to vertices.
    cmds.select(cmds.polyListComponentConversion(toVertex=True))
    # get the selected mesh and components
    sel = om.MSelectionList()
    om.MGlobal.getActiveSelectionList(sel)

    # If there isn't anything selected, I get out of the function.
    if not sel.length():
        return

    # Otherwise I get the MDagPath object of the selection as well as any
    # components on it that are currently selected.
    selected_components = om.MObject()
    dag = om.MDagPath()
    sel.getDagPath(0, dag, selected_components)

    dag.extendToShape()

    # check to see if the apiType of its shape node is 296, which is the type
    # for polygonal meshes. This iterator isn't designed for anything except
    # skinClusters on polygons
    if dag.apiType() != 296:
        om.MGlobal.displayError("Selection must be a polygon mesh.")
        return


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


def smooth_skin_weights(geo):
    """
    smooth weights on  given geometry
    """
    cmds.select(geo, replace=True)
    LOGGER.info('current selection: {}'.format(cmds.ls(sl=True)))
    mel.eval('doSmoothSkinWeightsArgList 3 { "0", "5", "0", "1"   }')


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
