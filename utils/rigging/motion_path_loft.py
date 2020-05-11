import logging
import maya.cmds
from supa.tools.lib.py_tools.maya import attributes
# reload(attributes)


SPACE = ' ' * 4


def create_motion_path_loft(locators, n=30):
    '''
        Creates n linear curves of length loc1 - loc2 with decreasing uValue
    '''
    logger.info('Creating motion_path_loft...')
    try:
        maya.cmds.undoInfo(openChunk=True)

        # get motion path nodes
        logger.info(
            '{}Getting motion path nodes from locators...'.format(SPACE))
        mo_path_nodes = []
        input_curves = []
        points = []
        for locator in locators:
            logger.info('{}- {}'.format(SPACE * 2, locator))
            mo_paths = set(
                maya.cmds.ls(
                    maya.cmds.listConnections(locator, s=True, d=False),
                    type='motionPath'))
            logger.debug('{}mo_paths: {}'.format(SPACE * 3, mo_paths))
            nodes_amount = len(mo_paths)
            if nodes_amount != 1:
                raise IndexError(
                    'Expected only 1 motionPath node, found: {}.'.format(
                        nodes_amount))
            mo_path = list(mo_paths)[0]
            logger.info('{}mo_path: {}'.format(SPACE * 3, mo_path))

            raw_input_curves = set(
                maya.cmds.ls(
                    maya.cmds.listConnections(
                        '.'.join([mo_path, 'geometryPath']),
                        s=True, d=False, p=False)))
            logger.debug(
                '{}raw_input_curves: {}'.format(SPACE * 3, raw_input_curves))
            curves_amount = len(raw_input_curves)
            if curves_amount != 1:
                raise IndexError(
                    'Expected 1 nurbsCurve shape, found: {}.'.format(
                        curves_amount))
            input_curve = list(raw_input_curves)[0]
            logger.info('{}input_curve: {}'.format(SPACE * 3, input_curve))

            mo_path_nodes.append(mo_path)
            input_curves.append(input_curve)

            position = maya.cmds.xform(locator, q=True, ws=True, t=True)
            logger.info('{}position: {}'.format(SPACE * 3, position))
            points.append(position)

        locators_amount = len(locators)
        nodes_amount = len(mo_path_nodes)
        logger.info(
            '{}Found {} motion path nodes from {} locators'.format(
                SPACE, locators_amount, nodes_amount))

        for i in range(n):
            logger.info('{}- i = {}'.format(SPACE, i))

            # Define names
            base_name = 'loft_{}'.format(i)
            curve_name = '_'.join([base_name, 'crv'])
            skin_cluster_name = '_'.join([base_name, 'crv'])

            logger.info(
                '{}Creating loft_curve{}...'.format(SPACE * 2, curve_name))
            loft_curve = maya.cmds.curve(d=1, p=points, name=curve_name)
            logger.info('{}loft_curve: {}'.format(SPACE * 3, loft_curve))

            loft_joints = []
            for point, mo_path, input_crv in zip(
                    points, mo_path_nodes, input_curves):
                # Define names
                base_name = '{}_{}_loft'.format(mo_path, i)
                joint_name = '_'.join([base_name, 'jnt'])
                mo_path_name = '_'.join([base_name, '_motionPath'])
                md_name = '_'.join([base_name, '_md'])

                logger.info('{}Creating joint node {}...'.format(
                    SPACE * 2, joint_name))
                maya.cmds.select(clear=True)
                loft_joint = maya.cmds.joint(p=point, n=joint_name)
                logger.info(
                    '{}loft_joint: {}'.format(SPACE * 3, loft_joint))
                loft_joints.append(loft_joint)

                logger.info(
                    '{}Gathering parameters from mo_path_node...'.format(
                        SPACE * 2))
                params = {}
                for param in (
                        'curve',
                        'worldUpType',
                        'worldUpObject',
                ):
                    logger.info('{}- {}'.format(SPACE * 3, param))
                    params[param] = maya.cmds.pathAnimation(
                        mo_path, **{'query': True, param: True})
                    logger.info('{}{}'.format(SPACE * 4, params[param]))
                logger.info('params: {}'.format(params))

                logger.info('{}Creating motionPath node {}...'.format(
                    SPACE * 2, mo_path_name))

                command = (
                    "maya.cmds.pathAnimation('{}', name='{}', **{})".format(
                        loft_joint, mo_path_name, params))
                logger.info("{}command: {}".format(SPACE * 3, command))

                loft_mo_path = maya.cmds.pathAnimation(
                    loft_joint, name=mo_path_name, **params)
                logger.info(
                    '{}loft_mo_path: {}'.format(SPACE * 3, loft_mo_path))

                attributes.break_connections(
                    '.'.join([loft_mo_path, 'uValue']))

                # Create multDoubleLinear node
                logger.info('{}Creating multDoubleLinear node {}...'.format(
                    SPACE * 2, mo_path_name))
                md = maya.cmds.createNode('multDoubleLinear', name=md_name)
                logger.info(
                    '{}md: {}'.format(SPACE * 3, md))
                maya.cmds.connectAttr(
                    '.'.join([mo_path, 'uValue']),
                    '.'.join([md, 'input1']))
                maya.cmds.setAttr(
                    '.'.join([md, 'input2']), i * 1.0/n)
                maya.cmds.connectAttr(
                    '.'.join([md, 'output']),
                    '.'.join([loft_mo_path, 'uValue']))

            maya.cmds.skinCluster(
                loft_curve,
                loft_joints,
                # tsb=True,
                maximumInfluences=1,
                name=skin_cluster_name)


    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return True


def run(n=30):
    locators = ('l_rainbow_loc', 'r_rainbow_loc')
    create_motion_path_loft(locators, n=n)
