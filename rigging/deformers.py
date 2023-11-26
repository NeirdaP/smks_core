"""Deformers Module."""
import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.utils.maya.attributes.add import add_attr
from smks_core.utils.maya.attributes import report_attributes
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.deformers import PM_DEFORMER_TYPES
from smks_core.utils.maya.history import get_history_deformers
from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.xforms import PM_TRANSFORM_TYPES


def get_handle_shape_attributes(handle_shape, indent=0):
    """
    Get a list of connectable attributes from handle shape that are connected
    to the deformer by Maya during any deformer creation
    :param handle_shape:
    :type handle_shape:
    :return:
    :rtype:
    """
    if not isinstance(handle_shape, (pm.nt.DeformSquash, pm.nt.DeformBend)):
        raise TypeError(f'Expected a deformer handle shape, got item of type: {type(handle_shape)}')

    ind = Indent(indent)
    non_linear_attrs = []
    LOGGER.debug(handle_shape)
    # attrs = pm.listAttr(handle_shape, m=True, c=True)
    attrs = ['deformerData', ]
    if attrs:
        # print('Found {} attrs'.format(len(attrs)))

        for attr in attrs:
            full_attr = f'{handle_shape}.{attr}'
            print(f'    - {full_attr}')
            connections = pm.listConnections(full_attr, type='nonLinear', c=True, p=True, s=False,
                                             d=True)
            for connection in connections:
                src_attr, dest_attr = connection
                LOGGER.info(f'dest_attr: {dest_attr.get(cb=True)}')
                if dest_attr.get(k=True):
                    non_linear_attrs.append(src_attr)

    if not non_linear_attrs:
        raise AttributeError(f'Unable to find any nonLinear attribute from handle_shape '
                             f'{handle_shape}.')
    non_linear_attrs.reverse()
    for non_linear_attr in non_linear_attrs:
        LOGGER.info(f'{ind.nt(1)}- {non_linear_attr} ({pm.getAttr(non_linear_attr)}.')

    return non_linear_attrs


def get_deformer_attributes(deformer):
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
    assert isinstance(deformer, PM_DEFORMER_TYPES), (f'Expected a deformer of type: '
                                                     f'{PM_DEFORMER_TYPES}, got: {deformer} of '
                                                     f'type: {type(deformer)}.')
    assert isinstance(leader_transform, PM_TRANSFORM_TYPES), (f'Expected a dest_transform of type: '
                                                            f'{PM_TRANSFORM_TYPES}, got: '
                                                            f'{leader_transform} of type: '
                                                            f'{PM_TRANSFORM_TYPES}.')
    ind = Indent(indent)

    LOGGER.info(f'deformer: {deformer}')

    LOGGER.info(f'dest_transform: {leader_transform}')
    if not pm.objExists(leader_transform):
        raise RuntimeError(f'Given dest_transform {leader_transform} does not exist.')

    # get attr list
    deformer_attributes = get_deformer_attributes(deformer)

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


def add_non_linear(geometries, deformer_type, name=None, controller=None,
                   custom_name='', remove_list=tuple(),
                   hide=('envelope', 'highBound', 'lowBound')):
    """

    :param geometries:
    :param deformer_type:
    :param name:
    :param controller:
    :param custom_name:
    :param remove_list: (tuple)
    :param hide: list of attribute name suffixes that should be hidden.
    :return:
    """
    """Add Non-Linear."""
    assert geometries, f'Expected geometries, got: {geometries}'
    valid_deformers = (NodeTypes.WAVE, NodeTypes.BEND, NodeTypes.SQUASH)
    assert deformer_type in valid_deformers, (f'Expected a deformer_type of type: '
                                              f'{valid_deformers}, got: {deformer_type}.')

    # Create deformer
    deformer, handle = pm.nonLinear(geometries, type=deformer_type, name=name)
    assert deformer, f'Expected deformer, got: {deformer}'

    connections = pm.listConnections(f'{deformer}.message')
    deformer_set = None
    for connected_node in connections:
        if connected_node.type() == 'objectSet':
            deformer_set = str(connected_node)

    if name:
        pm.rename(deformer, name)
        pm.rename(handle, f'{name}_handle')
        if deformer_set:
            new_name = f'{name}_set'
            LOGGER.info(f'Renaming {deformer_set} into {new_name}')
            pm.rename(deformer_set, new_name)

    LOGGER.info(f'Created deformer {deformer} and handle {handle} and deformer_set {deformer_set}.')

    if controller:
        # Report Attributes on Controller
        # maya.mel.eval('amSrc(amPath()+"librairies/amAttr_lib.mel");')
        remove_cmd = '{'
        if remove_list:
            for idx, item in enumerate(remove_list):
                LOGGER.info(f'idx: {idx}, item: {item}')
                if idx > 0:
                    remove_cmd += ', '
                    LOGGER.info(f'remove_cmd: {remove_cmd}')
                remove_cmd += f'"{item}"'
                LOGGER.info(f'remove_cmd: {remove_cmd}')

        remove_cmd += '}'
        LOGGER.debug(f'remove_cmd: {remove_cmd}')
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


def add_wave_deformer(geometries, name=None, controller=None, remove_list=[]):
    """Add Wave Deformer."""
    return add_non_linear(geometries, deformer_type='wave', name=name, controller=controller,
                          remove_list=remove_list)


# @undoable
def disable_deformers(item, exclude_types=[]):
    """Disable Deformers."""
    disabled_envelopes = []
    envelope_attrs = get_history_deformers(
        item, envelope_attributes=True)
    if envelope_attrs:
        LOGGER.info(f'Found {len(envelope_attrs)} envelope_attrs: {envelope_attrs}')
    for envelope_attr in envelope_attrs:
        if pm.getAttr(envelope_attr):
            pm.setAttr(envelope_attr, 0)
            disabled_envelopes.append(envelope_attr)
    return disabled_envelopes


def add_ff_deformer(geometries):
    pass
