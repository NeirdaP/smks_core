from __future__ import annotations

# Standard Libraries
import pprint

# Maya
from maya import cmds

# Pymel
import pymel.core as pm

from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)
# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, print_list
from smks_core.src.smks_utils.python import extract_digits

# Local Relative Imports
from .enums import MayaDeformerType
from .get import get_history_deformers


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
    skinClusters = cmds.ls(type='skinCluster')
    if not skinClusters:

        return 0
    total_amount = len(skinClusters)
    cmds.headsUpMessage(f'Reevaluating {total_amount} skinClusters...')
    count = 0
    for node in skinClusters:
        envelope_attr = f'{node}.envelope'
        current_value = cmds.getAttr(envelope_attr)
        if current_value:
            for value in (0, current_value):
                cmds.setAttr(envelope_attr, value)
            count += 1
    cmds.headsUpMessage(f'Reevaluated {count}/{total_amount} skinClusters.')
    return count


class MirrorFfd(object):
    """Mirror Ffd Class."""

    @staticmethod
    def _get_max_list(lattice):
        return [_ - 1 for _ in cmds.lattice(lattice, q=True, dv=True)]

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
        return cmds.ls(f'{self.lattice}{self.sep}[*][*][*]', flatten=True)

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
        cmds.undoInfo(openChunk=True)
        try:
            for point in self.points:

                position = cmds.xform(point, q=True, os=True, t=True)
                opposite_pt = self._get_opposite_point(point)
                opposite_pos = self._get_opposite_position(position)
                cmds.xform(opposite_pt, os=True, t=opposite_pos)
        finally:
            cmds.undoInfo(closeChunk=True)


def disable_deformers(geometry: str,
                      exclude_types: list=None) -> dict[str, float]:
    """
    Disable all Deformers affecting by setting their envelope attribute to 
    0.0 and
    return a dict of their previous value for later recovery.
    Args:
        geometry:
        exclude_types:

    Returns:
        dict of stored envelope attr value for each deformer.
    """

    if exclude_types is None:
        exclude_types = []

    disabled_envelopes = {}
    deformers = get_history_deformers(geometry)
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


def restore_deformers_state(envelope_weights: dict[str, float]):
    for envelope_attribute, value in envelope_weights.items():
        cmds.setAttr(envelope_attribute, value)


def create_non_linear_deformer(
        geometries: str | list[str],
        deformer_type: MayaDeformerType,
        core_name: str,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    name = naming_convention.compute_name(core_name, deformer_type)
    deformer, handle = cmds.nonLinear(geometries, type=deformer_type.value,
                                      name=name)
    return deformer, handle


def create_flare_deformer(geometries: str | list[str], name: str):
    return create_non_linear_deformer(geometries, MayaDeformerType.FLARE,
                                      name)


def create_lattice(
        geometries: str | list[str],
        core_name: str,
        minimum_size=0.1,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION)\
        -> list[str]:
    name = naming_convention.compute_name(core_name, MayaDeformerType.LATTICE)

    # ffd, lattice, base
    return cmds.lattice(geometries, oc=True, name=name,
                        divisions=(3, 2, 2),
                        minimumSize=minimum_size,
                        ignoreSelected=False)


def add_geometries_to_deformer(geometries: list[str], deformer: str):
    for geometry in geometries:
        LOGGER.info(f'Adding geometry: {geometry} to deformer: {deformer} of '
                    f'type: {cmds.objectType(deformer)}...')
        cmds.deformer(deformer, edit=True, frontOfChain=True, g=geometry)
