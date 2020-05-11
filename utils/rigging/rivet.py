"""Rivet Module."""
import maya.mel
import logging
import traceback
# from supa.tools.lib.py_tools import supa_math
from supa.tools.lib.py_tools.maya import attributes
from supa.tools.lib.py_tools.maya import xforms, shapes as maya_shapes
from . import create, lib


SPACE = ' ' * 4


def create_rivet(
        edges,
        transform_type=lib.DEFAULT_TRANSFORM_TYPE,
        shape_type='locator',
        shape_preset='LocatorThick',
        shape_direction=lib.DEFAULT_DIRECTION,
        item_ref_position='',
        check_twist=True,
        name='new',
        delete_tmp_curves=True,
        rivet_suffix='rivet',
):
    """Create rivet."""
    if len(edges) != 2:
        raise RuntimeError('Please provide 2 edges.')

    base_name = '_'.join([name, rivet_suffix])
    maya.cmds.undoInfo(openChunk=True)
    rivet_item = None

    # Override transform and shape types if none is specified
    if not transform_type:
        transform_type = lib.DEFAULT_TRANSFORM_TYPE
    if not shape_type:
        shape_type = 'locator'

    try:
        # Create nodes
        nodes = []
        node_types = ('loft', 'pointOnSurfaceInfo')
        for node_type in node_types:
            node_name = '_'.join([base_name, node_type])
            nodes.append(maya.cmds.createNode(node_type, name=node_name))
        loft, pointOnSurfaceInfo = nodes

        # set loft attributes
        maya.cmds.setAttr('{}.ic'.format(loft), s=2)
        for attr in ('u', 'rsn'):
            maya.cmds.setAttr('{}.{}'.format(loft, attr), True)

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
            logging.debug('{}edge_index: {}'.format(SPACE * 2, edge_index))

            # Create curveFromMeshEdge node
            node_type = 'curveFromMeshEdge'
            node_name = '{}_{}_{}'.format(base_name, i, node_type)
            curveFromMeshEdge = maya.cmds.createNode(node_type, name=node_name)

            # Set curveFromMeshEdge attributes
            for attr, value in zip(('ihi', 'ei[0]'), (1, edge_index)):
                maya.cmds.setAttr(
                    '{}.{}'.format(curveFromMeshEdge, attr), value)
            maya.cmds.connectAttr(
                '{}.w'.format(item_name), '{}.im'.format(curveFromMeshEdge))

            output_node = curveFromMeshEdge
            if check_twist:
                logging.debug('{}checking twist...'.format(SPACE * 3))
                curve = maya.cmds.curve(
                    d=1,
                    p=[(0, 0, 0), (0, 1, 0)],
                    name='{}_{}_{}'.format(base_name, i, 'crv'))
                logging.debug('{}curve: {}'.format(SPACE * 3, curve))
                shapes = maya.cmds.listRelatives(curve, shapes=True)
                cvs = []
                for shape in shapes:
                    logging.debug('{}- {}'.format(SPACE * 4, shape))
                    maya.cmds.connectAttr(
                        '{}.oc'.format(curveFromMeshEdge),
                        '{}.cr'.format(shape))
                    cvs = maya.cmds.ls(
                        '{}.cv[*]'.format(shape), fl=True, sn=True)

                    if not cvs:
                        raise RuntimeError(
                            'No Cv could be found from curveShape {}'.format(
                                shape))
                    logging.debug('{}cvs:'.format(SPACE * 5))
                    for cv in cvs:
                        logging.debug('{}- {}'.format(SPACE * 6, cv))
                if l_cvs:
                    twist = False
                    for j in range(2):
                        side_cvs = (cvs[j], cvs[1 - j])
                        diag_cvs = (cvs[j], l_cvs[j])
                        side_length = xforms.get_distance_between_items(
                            *side_cvs)
                        logging.debug(
                            '{}side {} ({}) length: {}'.format(
                                SPACE * 7, j, side_cvs, side_length))

                        diagonal_length = xforms.get_distance_between_items(
                            *diag_cvs)
                        logging.debug(
                            '{}diag {} ({}) length: {}'.format(
                                SPACE * 7,
                                j,
                                diag_cvs,
                                diagonal_length))

                        if side_length > diagonal_length:
                            logging.debug(
                                '{}side {}: dist({} > {})'.format(
                                    SPACE * 8, j, cvs[j], l_cvs[j]))
                            logging.warning(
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
                        reverseCurve = maya.cmds.createNode(
                            node_type, name='_'.join([base_name, node_type]))
                        maya.cmds.connectAttr(
                            '{}.oc'.format(curveFromMeshEdge),
                            '{}.ic'.format(reverseCurve))
                        output_node = reverseCurve
                else:
                    l_cvs = list(cvs)
                tmp_curves.append(curve)
            maya.cmds.connectAttr(
                '{}.oc'.format(output_node), '{}.ic[{}]'.format(loft, i))

        if tmp_curves and delete_tmp_curves:
            maya.cmds.select(clear=True)
            maya.cmds.delete(tmp_curves)

        # rivet_item = create.create_items(
        #     transform_type=transform_type,
        #     shape_type=shape_type,
        #     shape_preset=shape_preset,
        #     shape_direction=shape_direction,
        #     name=base_name)

        logging.info('transform_type: {}'.format(transform_type))
        rivet_item = create.create_item(
            transform_type=transform_type,
            shape_type=shape_type,
            shape_preset=shape_preset,
            shape_direction=shape_direction,
            # ref_transform=None,
            # matrix=list(IDENTITY),
            # scale=(1,)*3,
            name=base_name,
        )
        logging.info('rivet_item: {}'.format(rivet_item))

        node_type = 'aimConstraint'
        aimConstraint = maya.cmds.createNode(
            node_type, p=rivet_item, name='_'.join([base_name, node_type]))
        maya.cmds.setAttr('{}.tg[0].tw'.format(aimConstraint), 1)
        for attr, value in (('a', (0, 1, 0)), ('u', (0, 0, 1))):
            maya.cmds.setAttr(
                '{}.{}'.format(aimConstraint, attr), *value, type='double3')

        for axis in 'xyz':
            for channel in 'trs':
                maya.cmds.setAttr(
                    '{}.{}{}'.format(aimConstraint, channel, axis), k=False)
            maya.cmds.connectAttr(
                '{}.cr{}'.format(aimConstraint, axis),
                '{}.r{}'.format(rivet_item, axis))

        # Set pointOnSurfaceInfo attributes
        maya.cmds.connectAttr(
            '{}.os'.format(loft), '{}.is'.format(pointOnSurfaceInfo))

        maya.cmds.connectAttr(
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
            logging.info('nearest uv position: {}, {}'.format(
                u_value, v_value))
            settings_dict = {
                'parameterU': u_value,
                'parameterV': v_value,
                'turnOnPercentage': 0,
            }
        logging.debug('{}settings_dict: {}'.format(SPACE, settings_dict))

        for key, value in settings_dict.iteritems():
            new_attr = attributes.add_attr(
                rivet_item, 'double', key,
                min_value=0,
                max_value=1,
                dv=value)
            maya.cmds.connectAttr(
                new_attr,
                '.'.join([pointOnSurfaceInfo, key]))
            # maya.cmds.setAttr('{}.{}'.format(pointOnSurfaceInfo, key), value)
        for source, destination in (('n', 'tg[0].tt'), ('tv', 'wu')):
            maya.cmds.connectAttr(
                '{}.{}'.format(pointOnSurfaceInfo, source),
                '{}.{}'.format(aimConstraint, destination))

        maya.cmds.select(rivet_item, replace=True)
    except Exception:
        traceback.print_exc()
    maya.cmds.undoInfo(closeChunk=True)

    return rivet_item
