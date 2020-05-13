import logging
import maya.cmds
import traceback

SPACE = ' ' * 4


def matrix_constraint(
        leader, follower, mo=False,
        channels=('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz')):

    # Initialize logger #######################################################
    logger = logging.getLogger('matrix_constraint')
    logger.setLevel(logging.DEBUG)

    # Load matrixNodes plugin #################################################
    logger.debug('Loading matrixNodes plugin...')
    maya.cmds.loadPlugin('matrixNodes.mll')

    # Open a new Undo Chunk ###################################################
    maya.cmds.undoInfo(openChunk=True)

    try:
        logger.debug('leader: {}'.format(leader))
        logger.debug('follower: {}'.format(follower))

        # Create mult_matrix node
        logger.debug('Creating multMatrix node...')
        mult_mtx = maya.cmds.createNode('multMatrix')
        logger.debug('{}mult_mtx: {}'.format(SPACE, mult_mtx))

        # Create decompose_matrix node
        logger.debug('Creating decomposeMatrix node...')
        dcmp_mtx = maya.cmds.createNode('decomposeMatrix')
        logger.debug('{}dcmp_mtx: {}'.format(SPACE, dcmp_mtx))

        # Connect
        # If Maintain offset is required
        target_index = 0
        if mo:
            logger.debug('Maintain offset is required!')
            logger.debug(
                '{}Creating offset multMatrix node...'.format(SPACE))
            # Create mult_matrix node #########################################
            offset_mult_mtx = maya.cmds.createNode(
                'multMatrix', n='offset_mult_mtx')
            logger.debug(
                '{}offset_mult_mtx: {}'.format(SPACE * 2, offset_mult_mtx))
            maya.cmds.connectAttr(
                '.'.join((follower, 'worldMatrix[0]')),
                '.'.join((offset_mult_mtx, 'matrixIn[0]')))
            maya.cmds.connectAttr(
                '.'.join((leader, 'worldInverseMatrix[0]')),
                '.'.join((offset_mult_mtx, 'matrixIn[1]')))

            # Query existing offset ###########################################
            logger.debug(
                '{}Getting existing offset matrix...'.format(SPACE))
            offset_matrix = maya.cmds.getAttr(
                '{}.matrixSum'.format(offset_mult_mtx))
            maya.cmds.setAttr(
                '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))),
                offset_matrix, type='matrix')
            target_index += 1

            store_offset = True
            if store_offset:
                logger.debug(
                    '{}Creating decomposeMatrix node...'.format(SPACE * 2))
                store_offset_dcmp_mtx = maya.cmds.createNode('decomposeMatrix')
                logger.debug(
                    '{}store_offset_dcmp_mtx: {}'.format(
                        SPACE * 3, store_offset_dcmp_mtx))
        maya.cmds.connectAttr(
            '.'.join((leader, 'worldMatrix[0]')),
            '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))))
        target_index += 1

        # Check for Parent Relatives ##########################################
        logger.debug('Checking for parent relatives...')
        relatives = maya.cmds.listRelatives(leader, parent=True)

        if relatives:
            logger.debug(
                '{}Found {} Relative(s)'.format(SPACE, len(relatives)))
            logger.debug('{}relatives: {}'.format(SPACE * 2, relatives))
            follower_parent = relatives[0]
            maya.cmds.connectAttr(
                '.'.join((follower_parent, 'worldInverseMatrix[0]')),
                '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))))
        else:
            logger.debug('{}Unable to find any relative.'.format(SPACE))

        logger.debug(
            'Connecting mult_mtx.matrixSum into -> dcmp_matx.inputMatrix...')
        maya.cmds.connectAttr(
            '.'.join((mult_mtx, 'matrixSum')),
            '.'.join((dcmp_mtx, 'inputMatrix')))

        # Connect Attributes ##################################################
        for axis in ('X', 'Y', 'Z'):
            for transform in ('translate', 'rotate', 'scale'):
                maya.cmds.connectAttr(
                    '.'.join((
                        dcmp_mtx, 'output{}{}'
                        .format(transform.capitalize(), axis))),
                    '.'.join((follower, '{}{}'.format(transform, axis))))
    except Exception:
        traceback.print_exc()

    maya.cmds.undoInfo(closeChunk=True)
