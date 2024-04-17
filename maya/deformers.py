"""Deformers Module."""
import pprint

import maya.cmds as mc
import pymel.core as pm

from smks_core.maya.pymel_tools import get_pm_types
from smks_core.python import list_tools


DEFORMER_TYPES = ('nonLinear', )
PM_DEFORMER_TYPES = get_pm_types(DEFORMER_TYPES)


def get_deformer_from_handle(handle):
    """Return nonLinear deformer node connected to given handle."""
    connections = pm.listConnections(handle)
    deformers = []
    for connection in connections:
        if connection.type() == 'nonLinear' and connection not in deformers:
            deformers.append(connection)
    if not deformers:
        raise RuntimeError(f'Unable to find a deformer from given handle '
                           f'{handle}.')
    if len(deformers) > 1:
        raise RuntimeError(f'More than one deformer has been found from handle '
                           f'{handle}')
    return deformers[0]


def get_connected_deformers(item='', deformer_type='') -> list:
    """
    Use the listConnections command to find all the deformers affecting given
    geometry.
    Args:
        item (str):
        deformer_type (str): optional. Specify a deformer type to filter.
        Default is ''.

    Returns:

    """
    intermediate_type = 'objectSet'

    if mc.objExists(item) == 0:
        mc.headsUpMessage("Error: Give, item doesn't exist. Can only find a "
                          "deformer from a given item.")
    shapes = mc.listRelatives(item, shapes=True, ni=True)

    if not shapes:
        return

    searched_items = []
    for shape in shapes:
        connections = mc.listConnections(shape, s=True, t=intermediate_type)
        if not connections:
            continue

        for connection in connections:
            sub_connections = mc.listConnections(connection, s=True,
                                                 t=deformer_type)
            if not sub_connections:
                continue
            else:

                for sub_connection in sub_connections:
                    if sub_connection not in searched_items:
                        searched_items.append(sub_connection)
    return searched_items


def get_history_deformers(item) -> list:
    """
    Use the listHistory command to find all the deformers affecting given
    geometry.
    Args:
        item:

    Returns:

    """
    history = pm.listHistory(item)
    deformers = []
    for connection in history:
        connection_type = connection.type()
        if connection_type in ('skinCluster', ):
            deformers.append(connection)
        else:
            print(f'{connection} ({connection_type}) is not a valid deformer.')
    return deformers


def add_wrap(deformed_geo, name='new_wrap#'):
    """Add a wrap deformer to deform given geometry."""
    # Create Wrap deformer
    wrap = mc.deformer(deformed_geo, type='wrap', name=name)[0]

    settings = (
        (('shirt_msh2Shape', 'worldMatrix[0]'), 'geomMatrix'),
        (('cloth_wrap_geo', 'dropoff'), 'dropoff[0]'),
        (('cloth_wrap_geoBaseShape', 'worldMesh[0]'), 'basePoints[0]'),
        (('cloth_wrap_geo', 'inflType'), 'inflType[0]'),
        (('cloth_wrap_geo', 'smoothness'), 'smoothness[0]'),
        (('cloth_wrap_geoShape', 'worldMesh[0]'), 'driverPoints[0]'),
    )
    for (node, src_attr), dest_attr in settings:
        mc.connectAttr(f'{node}.{src_attr}', f'{wrap}.{dest_attr}')
    return wrap


def check_skinnable_geometries(transforms):
    for transform in transforms:
        shapes = pm.listRelatives(transform, s=True)
        no_intermediate_shapes = pm.listRelatives(transform, s=True, ni=True)
        assert no_intermediate_shapes, (f'Expected noIntermediate shapes for '
                                        f'transform {transform}, got: '
                                        f'{no_intermediate_shapes}.')


def fix_skinnable_geometries(transforms):
    successes = []
    fails = []
    fail_messages = {}
    for transform in transforms:
        messages = []
        shapes = pm.listRelatives(transform, s=True)
        no_intermediate_shapes = pm.listRelatives(transform, s=True, ni=True)
        if not no_intermediate_shapes and len(shapes) == 1:
            shapes[0].intermediateObject.set(False)
            successes.append(transform)
            continue
        if len(shapes) != 1:
            messages.append(f'Expected 1 intermediate shape for transform '
                            f'{transform}, got: {shapes}')
        if not no_intermediate_shapes:
            messages.append(f'Expected noIntermediate shapes for '
                            f'transform {transform}, got: '
                            f'{no_intermediate_shapes}')

        fails.append(transform)
        fail_messages[transform] = messages

    pprint.pprint(fail_messages)


def force_eval():
    """
    Force Maya to Reevaluate SkinClusters deformation.

    by settings all the scene skinCluster's enveloppe to 0 and then back to 1.
    """
    skinClusters = mc.ls(type='skinCluster')
    if not skinClusters:

        return 0
    total_amount = len(skinClusters)
    mc.headsUpMessage(f'Reevaluating {total_amount} skinClusters...')
    count = 0
    for node in skinClusters:
        envelope_attr = f'{node}.envelope'
        current_value = mc.getAttr(envelope_attr)
        if current_value:
            for value in (0, current_value):
                mc.setAttr(envelope_attr, value)
            count += 1
    mc.headsUpMessage(f'Reevaluated {count}/{total_amount} skinClusters.')
    return count


class MirrorFfd(object):
    """Mirror Ffd Class."""

    @staticmethod
    def _get_max_list(lattice):
        return [_ - 1 for _ in mc.lattice(lattice, q=True, dv=True)]

    def __init__(self, lattice, lattice2, mirror_axis=(1, 0, 0)):
        """Mirrors Ffd."""
        super(MirrorFfd, self).__init__()
        self.lattice = lattice
        self.lattice2 = lattice2
        self.mirror_axis = mirror_axis

        self.sep = '.pt'

        self.points = self._get_lattice_points()

        self._run()

    def _get_lattice_points(self):
        return mc.ls(f'{self.lattice}{self.sep}[*][*][*]', flatten=True)

    def _get_opposite_position(self, position):
        opposite_position = []
        for p, a in zip(position, self.mirror_axis):
            if a:
                opposite_position.append(-p)
            else:
                opposite_position.append(p)
        return opposite_position

    def _get_opposite_point(self, point):
        digits = list_tools.extract_digits(point)
        max_list = self._get_max_list(self.lattice)

        mirror_digits = []
        for d, m, a in zip(digits, max_list, self.mirror_axis):
            if a:
                result = (m - int(d)) * a
            else:
                result = d
            mirror_digits.append(result)

        mirror_point = self.sep.join([
            self.lattice2, ''.join([f'[{_}]' for _ in mirror_digits])])
        return mirror_point

    def _run(self):
        mc.undoInfo(openChunk=True)
        try:
            for point in self.points:

                position = mc.xform(point, q=True, os=True, t=True)
                opposite_pt = self._get_opposite_point(point)
                opposite_pos = self._get_opposite_position(position)
                mc.xform(opposite_pt, os=True, t=opposite_pos)
        finally:
            mc.undoInfo(closeChunk=True)
