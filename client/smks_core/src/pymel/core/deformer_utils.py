from pymel import core as pm

# Core - Maya
from ...maya.core.decorators import undoable
from smks_core.src.maya.core.nodes.attributes import (CustomMayaAttributeType)
from .nodes.attributes.utils import add_attr
from .attributes_utils import report_attributes

# Local Relative Imports
from .nodes.constants import PM_DEFORMER_TYPES
from smks_core.src.maya.core.nodes.dg.enums import MayaDgType
from smks_core.src.smks_utils.logging import LOGGER


def get_non_linear_deformer_attributes(deformer):
    """
    Return given deformer's keyable attributes.
    Args:
        deformer: nonLinear deformer node.

    Returns: list of keyable attributes

    Raises:
        AssertionError: if given input is not a deformer.

    """
    assert isinstance(deformer, PM_DEFORMER_TYPES), (f'Expected a deformer of type: '
                                                     f'{PM_DEFORMER_TYPES}, got: {deformer} of '
                                                     f'type: {type(deformer)}.')
    return pm.listAttr(deformer, m=True, c=True, k=True)


@undoable
def report_deformer_attributes(deformer, leader_transform: pm.nt.Transform,
                               custom_name: str=None) -> list[pm.Attribute]:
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
    add_attr(leader_transform, CustomMayaAttributeType.SEPARATOR,
             deformer.upper())

    reported_attributes = report_attributes(source_node=leader_transform,
                                            destination_node=deformer,
                                            attrs=deformer_attributes,
                                            prefix=custom_name)
    return reported_attributes


def add_non_linear(geometries: list,
                   deformer_type: MayaDgType,
                   name: str=None,
                   controller=None,
                   custom_name='',
                   remove_list: tuple=None,
                   hide=('envelope', 'highBound', 'lowBound')):
    """
    Add Non-Linear deformer.
    Args:
        geometries:
        deformer_type:
        name:
        controller:
        custom_name:
        remove_list:
        hide: list of attribute name suffixes that should be hidden.

    Returns:

    """

    assert geometries, f'Expected geometries, got: {geometries}'
    valid_deformers = (MayaDgType.WAVE, MayaDgType.BEND, MayaDgType.SQUASH)
    assert deformer_type in valid_deformers, (
        f'Expected a deformer_type of type: {valid_deformers}, '
        f'got: {deformer_type}.')
    if remove_list is None:
        remove_list = tuple()

    # Create deformer
    deformer, handle = pm.nonLinear(geometries,
                                    type=deformer_type.value, name=name)
    assert deformer, f'Expected deformer, got: {deformer}'

    connections = pm.listConnections(f'{deformer}.message')
    deformer_set = None
    for connected_node in connections:
        if connected_node.type() == MayaDgType.OBJECT_SET.value:
            deformer_set = str(connected_node)

    if name:
        pm.rename(deformer, name)
        pm.rename(handle, f'{name}_handle')
        if deformer_set:
            new_name = f'{name}_set'
            LOGGER.info(f'Renaming {deformer_set} into {new_name}')
            pm.rename(deformer_set, new_name)

    if controller:
        # Report Attributes on Controller
        # maya.mel.eval('amSrc(amPath()+"librairies/amAttr_lib.mel");')
        remove_cmd = '{'
        if remove_list:
            for idx, item in enumerate(remove_list):
                if idx > 0:
                    remove_cmd += ', '
                remove_cmd += f'"{item}"'

        remove_cmd += '}'
        # mel_command = (
        #     'amReportDeformerAttrs("%s", "%s", %s);'
        #     % (deformer, controller, remove_cmd))
        # print mel_command
        # maya.mel.eval(mel_command)

        reported_attributes = report_deformer_attributes(
            deformer, leader_transform=controller, custom_name=custom_name)
        if hide:
            for attr in reported_attributes:
                for suffix in hide:
                    if attr.attrName().endswith(suffix):
                        attr.set(keyable=False)
        # attributes.report_attributes(
        #     src_item=deformer,
        #     attrs=,
        #     dest_item=controller)
    return handle


def add_wave_deformer(geometries, name=None, controller=None, remove_list=()):
    """Add Wave Deformer."""
    return add_non_linear(geometries, deformer_type='wave', name=name,
                          controller=controller, remove_list=remove_list)
