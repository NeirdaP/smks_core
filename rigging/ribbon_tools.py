from smks_core.logging import LOGGER, Indent
import maya.cmds as mc
import pymel.core as pm


def get_uv_coordinates(surf_shape, position):
    LOGGER.debug('surf_shape: {}'.format(surf_shape))
    LOGGER.debug('position: {}'.format(position))
    # surf_shapes = mc.listRelatives(surf, shapes=True, noIntermediate=True)
    # LOGGER.debug('surf_shapes: {}'.format(surf_shapes))
    # if not surf_shapes:
    #     raise RuntimeError('surface {} has no shape'.format(surf))
    # if len(surf_shapes) > 1:
    #     raise IndexError(
    #         'More than 1 shape found for surface item {}.'.format(surf))
    # surf_shape = surf_shapes[0]
    closest_point_on_surface = mc.createNode(
        'closestPointOnSurface',
        n='_'.join([surf_shape, 'closest', 'point', 'on', 'surface']))
    mc.connectAttr(
        '.'.join([surf_shape, 'worldSpace[0]']),
        '.'.join([closest_point_on_surface, 'inputSurface']), force=True)
    mc.setAttr(
        '.'.join([closest_point_on_surface, 'inPosition']), *position)
    uv_val = []
    for channel in 'UV':
        uv_val.append(mc.getAttr(
            '{}.parameter{}'.format(closest_point_on_surface, channel)))
    return uv_val


def add_mass_compensation():
    """Add Mass Compensation."""
    ind = Indent(0)
    LOGGER.debug(f'{ind.nt()}Adding mass compensation on {pymel_limb} '
                f'ribbon...')
    # loft_shape = pm.listRelatives(self.geometry, shapes=True)[0]
    # curve_from_surf_node = pm.createNode('curveFromSurfaceIso',
    #                                      name=f'{self.base_name}_crvFromSurf')
    # curve_info_node = pm.createNode('curveInfo',
    #                                 name=f'{self.base_name}_curveInfo')
    curve_from_surf_node = _create_node(
        NodeTypes.CURVE_FROM_SURFACE_ISO)
    curve_info_node = _create_node(NodeTypes.CURVE_INFO)

    LOGGER.debug(f'{ind.nt(1)}curve_from_surf_node: {curve_from_surf_node}')
    LOGGER.debug(f'{ind.nt(1)}curve_info_node: {curve_info_node}')

    # pm.connectAttr(
    #     '{}.worldSpace[0]'.format(loft_shape),
    #     '{}.inputSurface'.format(curve_from_surf_node))
    pm.connectAttr(ribbon_geometry.getShape().worldSpace[0],
                   curve_from_surf_node.inputSurface)
    # pm.setAttr(
    #     '{}.isoparmDirection'.format(curve_from_surf_node), 0)
    curve_from_surf_node.isoparmDirection.set(1)
    # pm.setAttr('{}.isoparmValue'.format(curve_from_surf_node), .5)
    curve_from_surf_node.isoparmValue.set(1)
    # pm.connectAttr(
    #     '{}.outputCurve'.format(curve_from_surf_node),
    #     '{}.inputCurve'.format(curve_info_node))
    pm.connectAttr(curve_from_surf_node.outputCurve,
                   curve_info_node.inputCurve)

    self._add_attr('separator', ln='length_info', nn='[LENGTH INFO]')
    rest_length_attr = self._add_attr('double', 'rest_length',
                                      dv=self.length)
    current_length_attr = self._add_attr('double', 'current_length',
                                         dv=self.length)
    self._add_attr('separator', ln='stretch_info', nn='[STRETCH INFO]')
    stretch_ratio_attr = self._add_attr('double', 'stretch_ratio', dv=1.0)
    mass_comp_attr = self._add_attr('double', 'mass_compensation', dv=1.0)

    pm.connectAttr(curve_info_node.arcLength, current_length_attr)
    # divide to get stretch ratio
    stretch_ratio_md = self._create_node('multiplyDivide',
                                         extra_part='stretch_ratio')
    # pm.setAttr('{}.operation'.format(stretch_ratio_md), 2)
    stretch_ratio_md.operation.set(2)
    pm.connectAttr(current_length_attr, stretch_ratio_md.input1X)
    pm.connectAttr(rest_length_attr, stretch_ratio_md.input2X)
    pm.connectAttr(stretch_ratio_md.outputX, stretch_ratio_attr)

    # stretch_ratio_attr = mass_conservation.get_stretch_ratio_attr(
    # self.base_name)

    mass_comp_output = mass_conservation.add_mass_conservation(
        stretch_ratio_attr, core_name=self.base_name, side=self.side_name)
    pm.connectAttr(mass_comp_output, mass_comp_attr)

    for joint in self.follower_skin_joints:
        LOGGER.debug(f'{ind.nt(2)}joint: {joint}')
        for axis in 'xyz':
            LOGGER.debug(f'{ind.nt(3)}axis: {axis}')
            if axis == axes.get_axis_from_vector(self.aim_vector):
                source = stretch_ratio_attr
            else:
                source = mass_comp_attr
            LOGGER.debug(f'{ind.nt(3)}source: {source}')
            destination = f'{joint}.s{axis}'
            connections = set(pm.listConnections(destination, p=True))
            if connections:
                LOGGER.debug(
                    f'{ind.nt(3)}Found {len(connections)} already existing '
                    f'connection on destination attr {destination}')
                for i, connection in enumerate(connections):
                    LOGGER.debug(f'{ind.nt(4)}- {connection}')

                    name = f'{i + 1}_mass_comp'
                    LOGGER.debug(f'{ind.nt(5)}Creating multDoubleLinear '
                                f'node with name {name}')
                    mult = self._create_node('multDoubleLinear',
                                             extra_part=name)
                    pm.connectAttr(connection, f'{mult}.input1')
                    pm.connectAttr(f'{mult}.output', destination,
                                   force=True)
                    destination = f'{mult}.input2'
            pm.connectAttr(source, destination)

    for i in range(2):
        half_stretch_ratio_attr = self._get_half_stretch_ratio_attr(
            curve_from_surf_node, curve_info_node, half=i)


def attach_ribbon(radii, leader_anim_nulls, leader_anims):
    """
    Attach to ribbon to leader_anims
    :param radii:
    :type radii: list
    :param leader_anim_nulls:
    :type leader_anim_nulls:
    :param leader_anims:
    :type leader_anims:
    """
    for i, (jnt, anim_null) in enumerate(zip(radii, leader_anim_nulls)):
        if jnt:
            LOGGER.info(f'[{i}] Constraining jnt {jnt} > anim_null '
                        f'{anim_null}...')
            pm.parentConstraint(jnt, anim_null, mo=False)
        else:
            prev_leader_anim = leader_anims[i - 1]
            next_leader_anim = leader_anims[i + 1]
            pm.parentConstraint(prev_leader_anim, next_leader_anim,
                                anim_null, mo=False)
            LOGGER.info(f'[{i}] Constraining prev_leader_anim'
                        f'next_leader_anim '
                        f'{prev_leader_anim}, {next_leader_anim} > '
                        f'anim_null {anim_null}...')
