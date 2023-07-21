"""Rivet Module."""
# import maya.mel
import pymel.core as pm
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE
# from smks_core.utils.python import math_tools
from smks_core.utils.maya import attributes, decorators
from smks_core.utils.maya import xforms, shapes as maya_shapes
from smks_core.rigging.create import abstract
from smks_core.rigging import DEFAULT_TRANSFORM_TYPE, DEFAULT_AIM_AXIS


@decorators.undoable
def create_rivet(
        edges,
        transform_type=DEFAULT_TRANSFORM_TYPE,
        shape_type='locator',
        shape_preset='LocatorThick',
        shape_direction=DEFAULT_AIM_AXIS,
        item_ref_position='',
        check_twist=True,
        name='new',
        delete_tmp_curves=True,
        rivet_suffix='rivet'):
    """Create rivet."""
    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

    base_name = '_'.join([name, rivet_suffix])
    rivet_item = None

    # Override transform and shape types if none is specified
    if not transform_type:
        transform_type = DEFAULT_TRANSFORM_TYPE
        LOGGER.warning(
            'No transform type has been provided, hence default transform type'
            '  ({}) will be used.'.format(transform_type))
    if not shape_type:
        shape_type = 'locator'
        LOGGER.warning(
            'No shape type has been provided, hence default shape type ({}) '
            ' will be used.'.format(shape_type))

    # Create nodes
    nodes = []
    node_types = ('loft', 'pointOnSurfaceInfo')
    for node_type in node_types:
        node_name = '_'.join([base_name, node_type])
        nodes.append(pm.createNode(node_type, name=node_name))
    loft, pointOnSurfaceInfo = nodes

    # set loft attributes
    pm.setAttr('{}.ic'.format(loft), s=2)
    for attr in ('u', 'rsn'):
        pm.setAttr('{}.{}'.format(loft, attr), True)

    l_cvs = []
    tmp_curves = []
    for i, edge in enumerate(edges):
        # Get transform name from edge name
        item_name = edge.split('.')[0]

        edge_digits = [
            int(s) for s in edge.split('[')[-1].split(']') if s.isdigit()]
        if len(edge_digits) != 1:
            raise RuntimeError(
                'More than one index has been detected from edge {}.'
                .format(edge))
        edge_index = edge_digits[0]
        LOGGER.debug('{}edge_index: {}'.format(SPACE * 2, edge_index))

        # Create curveFromMeshEdge node
        node_type = 'curveFromMeshEdge'
        node_name = '{}_{}_{}'.format(base_name, i, node_type)
        curveFromMeshEdge = pm.createNode(node_type, name=node_name)

        # Set curveFromMeshEdge attributes
        for attr, value in zip(('ihi', 'ei[0]'), (1, edge_index)):
            pm.setAttr(
                '{}.{}'.format(curveFromMeshEdge, attr), value)
        pm.connectAttr(
            '{}.w'.format(item_name), '{}.im'.format(curveFromMeshEdge))

        output_node = curveFromMeshEdge
        if check_twist:
            LOGGER.debug('{}checking twist...'.format(SPACE * 3))
            curve = pm.curve(
                d=1,
                p=[(0, 0, 0), (0, 1, 0)],
                name='{}_{}_{}'.format(base_name, i, 'crv'))
            LOGGER.debug('{}curve: {}'.format(SPACE * 3, curve))
            shapes = pm.listRelatives(curve, shapes=True)
            cvs = []
            for shape in shapes:
                LOGGER.debug('{}- {}'.format(SPACE * 4, shape))
                pm.connectAttr(
                    '{}.oc'.format(curveFromMeshEdge),
                    '{}.cr'.format(shape))
                cvs = pm.ls(
                    '{}.cv[*]'.format(shape), fl=True, sn=True)

                if not cvs:
                    raise RuntimeError(
                        'No Cv could be found from curveShape {}'.format(
                            shape))
                LOGGER.debug('{}cvs:'.format(SPACE * 5))
                for cv in cvs:
                    LOGGER.debug('{}- {}'.format(SPACE * 6, cv))
            if l_cvs:
                twist = False
                for j in range(2):
                    side_cvs = (cvs[j], cvs[1 - j])
                    diag_cvs = (cvs[j], l_cvs[j])
                    side_length = xforms.get_distance_between_items(
                        *side_cvs)
                    LOGGER.debug(
                        '{}side {} ({}) length: {}'.format(
                            SPACE * 7, j, side_cvs, side_length))

                    diagonal_length = xforms.get_distance_between_items(
                        *diag_cvs)
                    LOGGER.debug(
                        '{}diag {} ({}) length: {}'.format(
                            SPACE * 7,
                            j,
                            diag_cvs,
                            diagonal_length))

                    if side_length > diagonal_length:
                        LOGGER.debug(
                            '{}side {}: dist({} > {})'.format(
                                SPACE * 8, j, cvs[j], l_cvs[j]))
                        LOGGER.warning(
                            "{}Side {} ({}) is longer than diagonal {} "
                            "({}) which may result in a twisted loft. "
                            "Reversing curve's direction".format(
                                SPACE * 8,
                                j,
                                side_length,
                                j,
                                diagonal_length))
                        twist = True
                if twist:
                    node_type = 'reverseCurve'
                    reverseCurve = pm.createNode(
                        node_type, name='_'.join([base_name, node_type]))
                    pm.connectAttr(
                        '{}.oc'.format(curveFromMeshEdge),
                        '{}.ic'.format(reverseCurve))
                    output_node = reverseCurve
            else:
                l_cvs = list(cvs)
            tmp_curves.append(curve)
        pm.connectAttr(
            '{}.oc'.format(output_node), '{}.ic[{}]'.format(loft, i))

    if tmp_curves and delete_tmp_curves:
        pm.select(clear=True)
        pm.delete(tmp_curves)

    # rivet_item = create.create_items(
    #     transform_type=transform_type,
    #     shape_type=shape_type,
    #     shape_preset=shape_preset,
    #     shape_direction=shape_direction,
    #     name=base_name)

    LOGGER.debug('transform_type: {}'.format(transform_type))
    rivet_item = abstract.dag_node(
        transform_type=transform_type,
        shape_type=shape_type,
        shape_preset=shape_preset,
        shape_direction=shape_direction,
        # ref_transform=None,
        # matrix=list(IDENTITY),
        # scale=(1,)*3,
        name=base_name,
    )
    LOGGER.debug('rivet_item: {}'.format(rivet_item))

    node_type = 'aimConstraint'
    aimConstraint = pm.createNode(
        node_type, p=rivet_item, name='{}_{}'.format(base_name, node_type))
    pm.setAttr('{}.tg[0].tw'.format(aimConstraint), 1)
    for attr, value in (('a', (0, 1, 0)), ('u', (0, 0, 1))):
        pm.setAttr('{}.{}'.format(aimConstraint, attr), *value, type='double3')

    for axis in 'xyz':
        for channel in 'trs':
            pm.setAttr(
                '{}.{}{}'.format(aimConstraint, channel, axis), k=False)
        pm.connectAttr(
            '{}.cr{}'.format(aimConstraint, axis),
            '{}.r{}'.format(rivet_item, axis))

    # Set pointOnSurfaceInfo attributes
    pm.connectAttr(
        '{}.os'.format(loft), '{}.is'.format(pointOnSurfaceInfo))

    pm.connectAttr(
        '{}.position'.format(pointOnSurfaceInfo),
        '{}.translate'.format(rivet_item))

    default_value = .5
    settings_dict = {
        'parameterU': default_value,
        'parameterV': default_value,
        'turnOnPercentage': 1,
    }
    if item_ref_position:
        u_value, v_value = maya_shapes.get_geometry_nearest_uv(
            input_geometry=loft,
            item_ref_position=item_ref_position)
        LOGGER.debug('nearest uv position: {}, {}'.format(
            u_value, v_value))
        settings_dict = {
            'parameterU': u_value,
            'parameterV': v_value,
            'turnOnPercentage': 0,
        }
    LOGGER.debug('{}settings_dict: {}'.format(SPACE, settings_dict))

    for key, value in settings_dict.items():
        new_attr = smks_core.utils.maya.attributes.add.add_attr(
            rivet_item, 'double', key,
            min_value=0,
            max_value=1,
            dv=value)
        pm.connectAttr(new_attr, '{}.{}'.format(pointOnSurfaceInfo, key))
        # pm.setAttr('{}.{}'.format(pointOnSurfaceInfo, key), value)
    for source, destination in (('n', 'tg[0].tt'), ('tv', 'wu')):
        pm.connectAttr(
            '{}.{}'.format(pointOnSurfaceInfo, source),
            '{}.{}'.format(aimConstraint, destination))

    pm.select(rivet_item, replace=True)

    return rivet_item
