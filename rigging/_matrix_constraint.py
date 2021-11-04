from smks_core.utils.python import logging_tools
import traceback
import maya.cmds as mc

SPACE = ' ' * 4


def matrix_constraint(
        leader, follower, mo=False,
        channels=('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz')):

    # Load matrixNodes plugin #################################################
    LOGGER.debug('Loading matrixNodes plugin...')
    mc.loadPlugin('matrixNodes.mll')

    # Open a new Undo Chunk ###################################################
    mc.undoInfo(openChunk=True)

    try:
        LOGGER.debug('leader: {}'.format(leader))
        LOGGER.debug('follower: {}'.format(follower))

        # Create mult_matrix node
        LOGGER.debug('Creating multMatrix node...')
        mult_mtx = mc.createNode('multMatrix')
        LOGGER.debug('{}mult_mtx: {}'.format(SPACE, mult_mtx))

        # Create decompose_matrix node
        LOGGER.debug('Creating decomposeMatrix node...')
        dcmp_mtx = mc.createNode('decomposeMatrix')
        LOGGER.debug('{}dcmp_mtx: {}'.format(SPACE, dcmp_mtx))

        # Connect
        # If Maintain offset is required
        target_index = 0
        if mo:
            LOGGER.debug('Maintain offset is required!')
            LOGGER.debug(
                '{}Creating offset multMatrix node...'.format(SPACE))
            # Create mult_matrix node #########################################
            offset_mult_mtx = mc.createNode(
                'multMatrix', n='offset_mult_mtx')
            LOGGER.debug(
                '{}offset_mult_mtx: {}'.format(SPACE * 2, offset_mult_mtx))
            mc.connectAttr(
                '.'.join((follower, 'worldMatrix[0]')),
                '.'.join((offset_mult_mtx, 'matrixIn[0]')))
            mc.connectAttr(
                '.'.join((leader, 'worldInverseMatrix[0]')),
                '.'.join((offset_mult_mtx, 'matrixIn[1]')))

            # Query existing offset ###########################################
            LOGGER.debug(
                '{}Getting existing offset matrix...'.format(SPACE))
            offset_matrix = mc.getAttr(
                '{}.matrixSum'.format(offset_mult_mtx))
            mc.setAttr(
                '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))),
                offset_matrix, type='matrix')
            target_index += 1

            store_offset = True
            if store_offset:
                LOGGER.debug(
                    '{}Creating decomposeMatrix node...'.format(SPACE * 2))
                store_offset_dcmp_mtx = mc.createNode('decomposeMatrix')
                LOGGER.debug(
                    '{}store_offset_dcmp_mtx: {}'.format(
                        SPACE * 3, store_offset_dcmp_mtx))
        mc.connectAttr(
            '.'.join((leader, 'worldMatrix[0]')),
            '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))))
        target_index += 1

        # Check for Parent Relatives ##########################################
        LOGGER.debug('Checking for parent relatives...')
        relatives = mc.listRelatives(leader, parent=True)

        if relatives:
            LOGGER.debug(
                '{}Found {} Relative(s)'.format(SPACE, len(relatives)))
            LOGGER.debug('{}relatives: {}'.format(SPACE * 2, relatives))
            follower_parent = relatives[0]
            mc.connectAttr(
                '.'.join((follower_parent, 'worldInverseMatrix[0]')),
                '.'.join((mult_mtx, 'matrixIn[{}]'.format(target_index))))
        else:
            LOGGER.debug('{}Unable to find any relative.'.format(SPACE))

        LOGGER.debug(
            'Connecting mult_mtx.matrixSum into -> dcmp_matx.inputMatrix...')
        mc.connectAttr(
            '.'.join((mult_mtx, 'matrixSum')),
            '.'.join((dcmp_mtx, 'inputMatrix')))

        # Connect Attributes ##################################################
        for axis in ('X', 'Y', 'Z'):
            for transform in ('translate', 'rotate', 'scale'):
                mc.connectAttr(
                    '.'.join((
                        dcmp_mtx, 'output{}{}'
                        .format(transform.capitalize(), axis))),
                    '.'.join((follower, '{}{}'.format(transform, axis))))
    except Exception:
        traceback.print_exc()

    mc.undoInfo(closeChunk=True)
