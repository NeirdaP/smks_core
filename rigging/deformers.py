"""Deformers Module."""
from smks_core.utils.python import logging_tools
# import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import attributes, decorators, history


SPACE = ' ' * 4


@decorators.undoable
def report_deformer_attributes(
        deformer, dest_item, custom_name='', explicit_long_name=True):
    """Report Deformer Attributes onto dest item."""
    if not pm.objExists(deformer):
        raise RuntimeError('Given deformer {} does not exist.'.format(
            deformer))

    if not pm.objExists(dest_item):
        raise RuntimeError('Given dest_item {} does not exist.'.format(
            dest_item))

    LOGGER.debug('deformer: {}'.format(deformer))
    LOGGER.debug('dest_item: {}'.format(dest_item))
    LOGGER.debug('explicit_long_name: {}'.format(explicit_long_name))

    # get attr list
    deformer_attributes = pm.listAttr(deformer, k=True, v=True)
    if not deformer_attributes:
        raise RuntimeError(
            'Unable to find any deformer attribute from deformer {}.'.format(
                deformer))

    new_leader_attr = attributes.add_attr(
        dest_item,
        'separator',
        deformer.upper())
    LOGGER.debug('deformer_attributes:')
    attributes.report_attributes(
        deformer,
        deformer_attributes,
        dest_item,
        custom_name=custom_name,
        explicit_long_name=explicit_long_name)
    # for deformer_attribute in deformer_attributes:
    #     LOGGER.debug('{}- {}'.format(SPACE, deformer_attribute))
    #     if '.' not in deformer_attribute:
    #         LOGGER.debug(
    #             "{}Creating new '{}' attribute on dest_item...".format(
    #                 SPACE * 2, deformer_attribute))
    #         full_src_attribute = '.'.join([deformer, deformer_attribute])
    #         short_name = deformer_attribute.split('|')[-1]
    #         LOGGER.debug('{}short_name: {}'.format(SPACE * 2, short_name))
    #         new_leader_attr = attributes.add_attr(
    #             dest_item,
    #             'double',
    #             '_'.join([deformer, short_name]),
    #             nn=short_name,
    #             dv=mc.getAttr(full_src_attribute))
    #         mc.connectAttr(
    #             new_leader_attr, full_src_attribute)
    #     else:
    #         LOGGER.debug(
    #             "{}Multi Attributes containing '.' are Ignored.".format(
    #                 SPACE * 2))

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
                print 'idx: {}, item: {}'.format(idx, item)
                if idx > 0:
                    remove_cmd += ', '
                    print 'remove_cmd: {}'.format(remove_cmd)
                remove_cmd += '"{}"'.format(item)
                print 'remove_cmd: {}'.format(remove_cmd)

        remove_cmd += '}'
        LOGGER.debug('remove_cmd: {}'.format(remove_cmd))
        # mel_command = (
        #     'amReportDeformerAttrs("%s", "%s", %s);'
        #     % (deformer, controller, remove_cmd))
        # print mel_command
        # maya.mel.eval(mel_command)

        report_deformer_attributes(
            deformer, dest_item=controller, custom_name=custom_name,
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
