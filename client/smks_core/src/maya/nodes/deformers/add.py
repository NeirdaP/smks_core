from typing import List

from maya import cmds as mc
from pymel import core as pm

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.nodes.deformers.tools import report_deformer_attributes
from smks_core.src.maya.nodes.dg.enums import MayaDgType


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


def add_non_linear(geometries: List,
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


def add_ffd_deformer(geometries):
    raise NotImplementedError('Please implement first.')
