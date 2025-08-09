import maya.cmds
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER


def auto_stretch_connect(cgfx_shader):
    logger = LOGGER.getLogger('maya_tools.krema')

    attrs = maya.cmds.listAttr(cgfx_shader, ud=True, m=True)
    if not attrs:
        logger.info('No attr found')
        return
    logger.debug('attrs ({}):'.format(len(attrs)))
    for attr in attrs:
        full_attr = '.'.join((cgfx_shader, attr))
        if 'Mapping' in attr:
            parent_attr = maya.cmds.addAttr(full_attr, p=True, q=True)

            if parent_attr != attr:
                continue
            logger.debug('{}- {}'.format(SPACE, attr))
            logger.debug('{}parent_attr: {}'.format(SPACE * 2, parent_attr))
            connections = maya.cmds.listConnections(
                '{}X'.format(full_attr), p=True)
            if not connections:
                continue

            logger.debug(
                '{}connections ({}):'.format(SPACE * 2, len(connections)))
            for connection in connections:
                logger.debug('{}- {}'.format(SPACE * 3, connection))
                # Get limb
                name_parts = connection.split('_')
                side, limb = name_parts[:2]
                sided_limb = '_'.join((side, limb))
                logger.debug('{}sided_limb: {}'.format(SPACE * 4, sided_limb))

                # Get initial globalScale_MD node
                if 'globalScale_MD' in connection:
                    globalScale_md = connection.split('.')[0]

                    # Get controller
                    controller = '{}_anim'.format(sided_limb)
                    logger.debug(
                        '{}controller: {}'.format(SPACE * 5, controller))

                    # Get Rivet
                    rivet = '{}_rivet'.format(sided_limb)
                    logger.debug('{}rivet: {}'.format(SPACE * 5, rivet))

                    # Override rivet and controller if needed
                    if limb in ('pupil', 'eyelidHigh', 'eyelidLow'):
                        logger.debug(
                            '{}Exception detected using altrenative rivet and '
                            'controller...'.format(SPACE * 6))
                        rivet = rivet.replace(limb, 'eyeball')
                        controller = controller.replace(limb, 'eyeball')
                        logger.debug(
                            '{}controller: {}'.format(SPACE * 6, controller))
                        logger.debug('{}rivet: {}'.format(SPACE * 6, rivet))

                    mass_compensation_attr = (
                        '{}.mass_compensation'.format(controller))

                    mass_comp_value_attr = ('{}.mass_comp_value'.format(rivet))
                    squash_value_attr = ('{}.squash_value'.format(rivet))

                    base_name = '_'.join((sided_limb, 'auto', 'stretch'))
                    md_name = '_'.join((base_name, 'md'))
                    blend_name = '_'.join((base_name, 'blend'))

                    # Create multiply divide auto_stretch_md
                    md = maya.cmds.createNode('multiplyDivide', name=md_name)
                    logger.debug('{}Created md: {}'.format(SPACE * 6, md))

                    # Create blend color
                    blend_colors = maya.cmds.createNode(
                        'blendColors', name=blend_name)
                    logger.debug(
                        '{}Created blend_colors: {}'
                        .format(SPACE * 6, blend_colors))

                    maya.cmds.setAttr(
                        '{}.color2'.format(blend_colors), 1, 1, 1)

                    # Connect blend color
                    maya.cmds.connectAttr(
                        mass_compensation_attr,
                        '{}.blender'.format(blend_colors))

                    for axis, channel, rivet_attr in (
                            ('X', 'R', squash_value_attr),
                            ('Y', 'G', mass_comp_value_attr)):
                        maya.cmds.connectAttr(
                            '{}.output{}'.format(blend_colors, channel),
                            '{}.input1{}'.format(md, axis))
                        maya.cmds.connectAttr(
                            '{}.output{}'.format(globalScale_md, axis),
                            '{}.input2{}'.format(md, axis))

                        maya.cmds.connectAttr(
                            rivet_attr,
                            '{}.color1{}'.format(blend_colors, channel))

                        maya.cmds.connectAttr(
                            '{}.output{}'.format(md, axis),
                            '{}{}'.format(full_attr, axis), f=True)


def run():
    import traceback

    try:

        from smks_core.src.projects.krema import auto_stretch_shader_connect
        reload(auto_stretch_shader_connect)
        auto_stretch_shader_connect.auto_stretch_connect('facial_cgfxShader')
    except Exception:
        traceback.print_exc()
