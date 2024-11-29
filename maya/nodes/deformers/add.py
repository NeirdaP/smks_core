from maya import cmds as mc
from pymel import core as pm

from smks_core.logging import LOGGER
from smks_core.maya.nodes.deformers.tools import report_deformer_attributes
from smks_core.maya.nodes.enums import MayaNodeType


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


def add_non_linear(geometries, deformer_type, name=None, controller=None,
                   custom_name='', remove_list=tuple(),
                   hide=('envelope', 'highBound', 'lowBound')):
    """
    Add Non-Linear deformer.
    :param geometries:
    :param deformer_type:
    :param name:
    :param controller:
    :param custom_name:
    :param remove_list: (tuple)
    :param hide: list of attribute name suffixes that should be hidden.
    :return:
    """
    assert geometries, f'Expected geometries, got: {geometries}'
    valid_deformers = (MayaNodeType.WAVE, MayaNodeType.BEND, MayaNodeType.SQUASH)
    assert deformer_type in valid_deformers, (
        f'Expected a deformer_type of type: {valid_deformers}, '
        f'got: {deformer_type}.')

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

    LOGGER.info(f'Created deformer: {deformer}, handle: {handle} and '
                f'deformer_set: {deformer_set}.')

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


def add_wave_deformer(geometries, name=None, controller=None, remove_list=()):
    """Add Wave Deformer."""
    return add_non_linear(geometries, deformer_type='wave', name=name,
                          controller=controller, remove_list=remove_list)


def add_ffd_deformer(geometries):
    raise NotImplementedError('Please implement first.')
