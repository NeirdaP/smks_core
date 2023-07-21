"""Deformers Module."""
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, Indent
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import attributes, decorators, history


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
        raise TypeError(
            'Expected a deformer handle shape, got item of type: {}'.format(
                type(handle_shape)))

    ind = Indent(indent)
    non_linear_attrs = []
    LOGGER.debug(handle_shape)
    attrs = pm.listAttr(handle_shape, m=True, c=True)
    if attrs:
        # print('Found {} attrs'.format(len(attrs)))

        for attr in attrs:
            # print('{}- {}'.format(' ' * 4, attr))
            connections = pm.listConnections('{}.{}'.format(handle_shape, attr),
                                             type='nonLinear', c=True, p=True,
                                             s=False, d=True)
            for connection in connections:

                src_attr, dest_attr = connection
                LOGGER.info('dest_attr: {}'.format(dest_attr.get(cb=True)))
                if dest_attr.get(k=True):
                    non_linear_attrs.append(src_attr)

    if not non_linear_attrs:
        raise AttributeError(
            'Unable to find any nonLinear attribute from handle_shape {}.'
                .format(handle_shape))
    non_linear_attrs.reverse()
    for non_linear_attr in non_linear_attrs:
        LOGGER.info('{}- {} ({})'.format(ind.nt(1), non_linear_attr,
                                   pm.getAttr(non_linear_attr, type=True)))

    return non_linear_attrs


@decorators.undoable
def report_deformer_attributes(
        handle_transform, dest_transform, custom_name='',
        explicit_long_name=True,
        indent=0):
    """
    Report Deformer Attributes onto dest item.
    :param handle_shape:
    :type handle_shape: deformerHandleShape
    :param dest_transform: destination transform that will recieved new
    leader attributes
    :type dest_transform: transform
    :param custom_name:
    :type custom_name: str, unicode
    :param explicit_long_name: if true, a long name for the attribute
    including the deformer name will be used
    :type explicit_long_name: bool
    :param indent: logger indent value
    :type indent: int
    :return: True if success
    :rtype: bool
    """
    ind = Indent(indent)

    LOGGER.info('handle_transform: {}'.format(handle_transform))
    if not pm.objExists(handle_transform):
        raise RuntimeError('Given handle_transform {} does not exist.'.format(
            dest_transform))

    LOGGER.info('dest_transform: {}'.format(dest_transform))
    if not pm.objExists(dest_transform):
        raise RuntimeError('Given dest_transform {} does not exist.'.format(
            dest_transform))

    LOGGER.info('explicit_long_name: {}'.format(explicit_long_name))
    if not isinstance(explicit_long_name, bool):
        raise TypeError('Expected an explicit_long_name value of type bool, '
                        'got {}'.format(type(explicit_long_name)))

    handle_shape = handle_transform.getShape()
    LOGGER.info('handle_shape: {}'.format(handle_shape))
    # get attr list
    deformer_attributes = get_handle_shape_attributes(handle_shape)

    # Reporting Deformer Attributes
    LOGGER.info('Reporting {} deformer attributes:'.format(
        len(deformer_attributes)))

    # Adding Separator attribute
    smks_core.utils.maya.attributes.add.add_attr(dest_transform, 'separator', handle_shape.upper())

    for deformer_attribute in deformer_attributes:
        LOGGER.info('{}- {}'.format(ind.nt(1), deformer_attribute))

    attributes.report_attributes(
        handle_shape,
        deformer_attributes,
        dest_transform,
        custom_name=custom_name,
        explicit_long_name=explicit_long_name)
    return True


def add_nonLinear(
        geometries, deformer_type, name=None, controller=None,
        custom_name='', remove_list=[]):
    """Add Non Linear."""
    if deformer_type not in ('wave', 'bend', 'squash'):
        raise TypeError(
            "Deformer type '{}' is not valid.".format(deformer_type))

    # Create deformer
    deformer, handle = pm.nonLinear(geometries, type=deformer_type, name=name)

    connections = pm.listConnections('{}.message'.format(deformer))
    deformer_set = None
    for connected_node in connections:
        if connected_node.type() == 'objectSet':
            deformer_set = str(connected_node)

    if name:
        pm.rename(deformer, name)
        pm.rename(handle, '{}_handle'.format(name))
        pm.rename(deformer_set, '{}_set'.format(name))

    LOGGER.debug(
        'Created deformer {} and handle {} and deformer {}'
        .format(deformer, handle, deformer_set))

    if controller:
        # Report Attributes on Controller
        # maya.mel.eval('amSrc(amPath()+"librairies/amAttr_lib.mel");')
        remove_cmd = '{'
        if remove_list:
            for idx, item in enumerate(remove_list):
                LOGGER.info('idx: {}, item: {}'.format(idx, item))
                if idx > 0:
                    remove_cmd += ', '
                    LOGGER.info('remove_cmd: {}'.format(remove_cmd))
                remove_cmd += '"{}"'.format(item)
                LOGGER.info('remove_cmd: {}'.format(remove_cmd))

        remove_cmd += '}'
        LOGGER.debug('remove_cmd: {}'.format(remove_cmd))
        # mel_command = (
        #     'amReportDeformerAttrs("%s", "%s", %s);'
        #     % (deformer, controller, remove_cmd))
        # print mel_command
        # maya.mel.eval(mel_command)

        report_deformer_attributes(
            deformer, dest_transform=controller, custom_name=custom_name,
            explicit_long_name=True)
        # attributes.report_attributes(
        #     src_item=deformer,
        #     attrs=,
        #     dest_item=controller)
    return handle


def add_wave_deformer(geometries, name=None, controller=None, remove_list=[]):
    """Add Wave Deformer."""
    return add_nonLinear(
        geometries, deformer_type='wave', name=name, controller=controller,
        remove_list=remove_list)


# @decorators.undoable
def disable_deformers(item, exclude_types=[]):
    """Disable Deformers."""
    disabled_envelopes = []
    envelope_attrs = history.get_history_deformers(
        item, envelope_attributes=True)
    if envelope_attrs:
        LOGGER.info('Found {} envelope_attrs: {}'.format(
            len(envelope_attrs), envelope_attrs))
    for envelope_attr in envelope_attrs:
        if pm.getAttr(envelope_attr):
            pm.setAttr(envelope_attr, 0)
            disabled_envelopes.append(envelope_attr)
    return disabled_envelopes


def add_ff_deformer(geometries):
    pass
