import pprint

import pymel.core as pm
from maya import cmds as mc

from smks_core.logging import LOGGER, Indent
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.decorators import undoable
from smks_core.maya.nodes.attributes.report import report_attributes
from smks_core.maya.nodes.deformers.get import get_history_deformers
from smks_core.maya.nodes.deformers.non_linears.get import (
    get_non_linear_deformer_attributes)
from smks_core.python.lists import extract_digits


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

    by settings all the scene skinCluster's envelope to 0 and then back to 1.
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
        digits = extract_digits(point)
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


def disable_deformers(item, exclude_types=[]):
    """Disable Deformers."""
    disabled_envelopes = []
    deformers = get_history_deformers(item)
    envelope_attrs = [deformer.envelope for deformer in deformers]
    if envelope_attrs:
        LOGGER.info(f'Found {len(envelope_attrs)} envelope_attrs: {envelope_attrs}')
    for envelope_attr in envelope_attrs:
        if pm.getAttr(envelope_attr):
            pm.setAttr(envelope_attr, 0)
            disabled_envelopes.append(envelope_attr)
    return disabled_envelopes


@undoable
def report_deformer_attributes(deformer, leader_transform, custom_name='', indent=0):
    """
    Report Deformer Attributes onto dest item.
    :param deformer:
    :type deformer: deformerHandleShape
    :param leader_transform: transform node that will hold the new leader
    attributes
    :type leader_transform: transform
    :param custom_name:
    :type custom_name: str, unicode
    :param indent: logger indent value
    :type indent: int
    :return: True if success
    :rtype: list
    """

    ind = Indent(indent)

    LOGGER.info(f'deformer: {deformer}')

    LOGGER.info(f'dest_transform: {leader_transform}')
    if not pm.objExists(leader_transform):
        raise RuntimeError(f'Given dest_transform {leader_transform} does not exist.')

    # get attr list
    deformer_attributes = get_non_linear_deformer_attributes(deformer)

    # Reporting Deformer Attributes
    LOGGER.info(f'Reporting {len(deformer_attributes)} deformer attributes:')

    # Adding Separator attribute
    add_attr(leader_transform, 'separator', deformer.upper())

    for deformer_attribute in deformer_attributes:
        LOGGER.info(f'{ind.nt(1)}- {deformer_attribute}')

    reported_attributes = report_attributes(source_item=leader_transform,
                                            destination_item=deformer,
                                            attrs=deformer_attributes,
                                            prefix=custom_name)
    return reported_attributes
