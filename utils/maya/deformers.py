"""Deformers Module."""
import logging
import maya.cmds as mc
import maya.mel
from smks_core.utils.python import list_tools

SPACE = ' ' * 4


def get_deformer_from_handle(handle):
    """Return nonLinear deformer node connected to given handle."""
    connections = mc.listConnections(handle)
    deformers = []
    logging.debug('{} connections:'.format(handle))
    for connection in connections:
        object_type = mc.objectType(connection)
        logging.debug('{}- {} ({})'.format(SPACE, connection, object_type))
        if object_type == 'nonLinear' and connection not in deformers:
            deformers.append(connection)
    if not deformers:
        raise RuntimeError(
            'Unable to find a deformer from given handle {}.'.format(handle))
    if len(deformers) > 1:
        raise RuntimeError(
            'More than one deformer has been found from handle {}.'.format(
                handle))
    return deformers[0]


def get_related_deformer(item='', deformer_type=''):
    """
    Return every deformer affecting given item.

    (or every deformer of the specified type).
    """
    intermediate_type = 'objectSet'

    if mc.objExists(item) == 0:
        mc.headsUpMessage(
            "Error: Give, item doesn't exist. Can only find a deformer from a "
            "given item.")

    logging.debug(
        '{}Looking for item {}" shapes (no intermediate)...'
        .format(SPACE, item))
    shapes = mc.listRelatives(item, shapes=True, ni=True)

    if not shapes:
        logging.debug('No shape found on item {}"'.format(SPACE * 2, item))
        return

    logging.debug('{}shapes: {}'.format(SPACE, shapes))

    searched_items = []
    for shape in shapes:
        logging.debug(
            '{}Looking for connections of type "{}" on shape "{}"...'
            .format(SPACE * 2, intermediate_type, shape))
        connections = mc.listConnections(
            shape, s=True, t=intermediate_type)
        if not connections:
            logging.debug(
                '{}No connection found on shape {}"'.format(SPACE * 4, shape))
            return
        logging.debug('{}connections: {}'.format(SPACE * 2, connections))

        logging.debug(
            '{}\nLooking for sub_connections of type {}" on each connection...'
            .format(SPACE, deformer_type))

        for connection in connections:
            logging.debug(
                '{}connection: "{}"...'.format(SPACE * 3, connection))
            sub_connections = mc.listConnections(
                connection, s=True, t=deformer_type)
            if not sub_connections:
                logging.debug(
                    '{}No sub_connections found on connection "{}"'
                    .format(SPACE * 4, connection))
            else:
                logging.debug(
                    '{}Found sub_connection(s) of type "{}".'
                    .format(SPACE * 4, deformer_type))
                for sub_connection in sub_connections:
                    logging.debug(
                        'sub_connection: {}'.format(SPACE * 5, sub_connection))
                    if sub_connection not in searched_items:
                        searched_items.append(sub_connection)

    logging.debug('{}searched_items: {}'.format(SPACE, searched_items))
    return searched_items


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
    for source_tuple, dest_attr in settings:
        mc.connectAttr(
            '.'.join(source_tuple), '.'.join([wrap, dest_attr]))
    return wrap


def disable_deformers(item, exclude_types=[]):
    """Disable Deformers."""
    SPACE = ' ' * 4
    history_entries = mc.listHistory(item)
    disabled_envelopes = []
    if not history_entries:
        logging.error("item '{}' has no history entries.".format(item))
        return False
    logging.debug(
        "item '{}' has {} entries.".format(item, len(history_entries)))
    for entry in history_entries:
        envelope_attr = '{}.envelope'.format(entry)
        if mc.objExists(envelope_attr):
            logging.debug(
                '{}{} ({}) has an enveloppe attribute ({})!'
                .format(
                    SPACE, entry, mc.objectType(entry), envelope_attr
                )
            )
            mc.setAttr(envelope_attr, 0)
            disabled_envelopes.append(envelope_attr)
    return disabled_envelopes


def force_eval():
    """
    Force Maya to Reevaluate SkinClusters deformation.

    by settings all the scene skinCluster's enveloppe to 0 and then back to 1.
    """
    skinClusters = mc.ls(type='skinCluster')
    if not skinClusters:

        return 0
    total_amount = len(skinClusters)
    mc.headsUpMessage(
        'Reevaluating {} skinClusters...'.format(total_amount))
    count = 0
    for node in skinClusters:
        envelope_attr = '{}.envelope'.format(node)
        current_value = mc.getAttr(envelope_attr)
        if current_value:
            for value in (0, current_value):
                mc.setAttr(envelope_attr, value)
            count += 1
    mc.headsUpMessage(
        'Reevaluated {}/{} skinClusters.'.format(count, total_amount))
    return count


class MirrorFfd(object):
    """Mirror Ffd Class."""

    @staticmethod
    def _get_max_list(lattice):
        return [_ - 1 for _ in maya.cmds.lattice(lattice, q=True, dv=True)]

    def __init__(self, lattice, lattice2, mirror_axis=(1, 0, 0)):
        """Mirrors Ffd."""
        super(MirrorFfd, self).__init__()
        self.lattice = lattice
        self.lattice2 = lattice2
        self.mirror_axis = mirror_axis

        self.sep = '.pt'
        logging.debug('self.lattice: {}'.format(self.lattice))

        self.points = self._get_lattice_points()

        self._run()

    def _get_lattice_points(self):
        return maya.cmds.ls(
            '{}{}{}'.format(self.lattice, self.sep, '[*]' * 3), flatten=True)

    def _get_opposite_position(self, position):
        opposite_position = []
        for p, a in zip(position, self.mirror_axis):
            if a:
                opposite_position.append(-p)
            else:
                opposite_position.append(p)
        return opposite_position

    def _get_opposite_point(self, point):
        logging.debug('point: {}'.format(point))
        digits = list_tools.extract_digits(point)
        max_list = self._get_max_list(self.lattice)

        mirror_digits = []
        for d, m, a in zip(digits, max_list, self.mirror_axis):
            if a:
                logging.debug('{}{} - int({})) * {}'.format(SPACE, m, d, a))
                result = (m - int(d)) * a
                logging.debug('{}result: {}'.format(SPACE, result))
            else:
                result = d
            mirror_digits.append(result)
        logging.debug('mirror_digits: {}'.format(mirror_digits))

        mirror_point = self.sep.join([
            self.lattice2, ''.join(['[{}]'.format(_) for _ in mirror_digits])])
        logging.debug('mirror_point: {}'.format(mirror_point))
        return mirror_point

    def _run(self):
        maya.cmds.undoInfo(openChunk=True)
        try:
            for point in self.points:
                logging.debug('{}- {}'.format(SPACE, point))

                position = maya.cmds.xform(point, q=True, os=True, t=True)
                logging.debug('{}- {}'.format(SPACE, point))

                opposite_pt = self._get_opposite_point(point)
                logging.debug(
                    '{}opposite_pt: {}'.format(SPACE * 2, opposite_pt))

                opposite_pos = self._get_opposite_position(position)
                logging.debug(
                    '{}opposite_pos: {}'.format(SPACE * 2, opposite_pos))

                maya.cmds.xform(opposite_pt, os=True, t=opposite_pos)
        finally:
            maya.cmds.undoInfo(closeChunk=True)
