import pprint
from typing import List, Dict

import pymel.core as pm
from maya import cmds as mc, cmds
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.enums import ExtendedAttributeType
from smks_core.src.maya.nodes.attributes.report import report_attributes
from smks_core.src.maya.nodes.deformers.get import get_history_deformers
from smks_core.src.maya.nodes.deformers.non_linears.get import (
    get_non_linear_deformer_attributes)
from smks_core.src.python.lists import extract_digits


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


def disable_deformers(item: Transform,
                      exclude_types: list=None) -> Dict[str, float]:
    """Disable Deformers."""
    if exclude_types is None:
        exclude_types = []

    disabled_envelopes = {}
    deformers = get_history_deformers(str(item))
    print_list(deformers, 'deformers')

    envelope_attrs = [f'{_}.envelope' for _ in deformers]
    if not envelope_attrs:
        LOGGER.warning(f'Found {len(envelope_attrs)} envelope_attrs: '
                       f'{envelope_attrs}')
        return {}

    for envelope_attr in envelope_attrs:
        value = cmds.getAttr(envelope_attr)
        if value:
            cmds.setAttr(envelope_attr, 0)
            disabled_envelopes[envelope_attr] = value
    return disabled_envelopes


@undoable
def report_deformer_attributes(deformer, leader_transform: pm.nt.Transform,
                               custom_name: str=None) -> List[pm.Attribute]:
    """
    Report Deformer Attributes onto dest item.
    Args:
        deformer: deformerHandleShape
        leader_transform: transform node that will hold the new leader
        custom_name:

    Returns:
        True if success.
    """
    if custom_name is None:
        custom_name = ''

    if not pm.objExists(leader_transform):
        raise RuntimeError(f'Given dest_transform {leader_transform} does not '
                           f'exist.')

    # get attr list
    deformer_attributes = get_non_linear_deformer_attributes(deformer)

    # Adding Separator attribute
    add_attr(leader_transform, ExtendedAttributeType.SEPARATOR,
             deformer.upper())

    reported_attributes = report_attributes(source_node=leader_transform,
                                            destination_node=deformer,
                                            attrs=deformer_attributes,
                                            prefix=custom_name)
    return reported_attributes
