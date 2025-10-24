from pymel import core as pm

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent
from smks_core.src.maya.nodes.deformers.config import PM_DEFORMER_TYPES


def get_deformer_from_handle(handle):
    """Return nonLinear deformer node connected to given handle."""
    connections = pm.listConnections(handle)
    deformers = []
    for connection in connections:
        if connection.type() == 'nonLinear' and connection not in deformers:
            deformers.append(connection)
    if not deformers:
        raise RuntimeError(f'Unable to find a deformer from given handle '
                           f'{handle}.')
    if len(deformers) > 1:
        raise RuntimeError(f'More than one deformer has been found from handle '
                           f'{handle}')
    return deformers[0]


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
        raise TypeError(f'Expected a deformer handle shape, got item of type: '
                        f'{type(handle_shape)}')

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
            connections = pm.listConnections(full_attr, type='nonLinear',
                                             c=True, p=True, s=False, d=True)
            for connection in connections:
                src_attr, dest_attr = connection
                LOGGER.info(f'dest_attr: {dest_attr.get(cb=True)}')
                if dest_attr.get(k=True):
                    non_linear_attrs.append(src_attr)

    if not non_linear_attrs:
        raise AttributeError(f'Unable to find any nonLinear attribute from '
                             f'handle_shape {handle_shape}.')
    non_linear_attrs.reverse()
    for non_linear_attr in non_linear_attrs:
        LOGGER.info(f'{ind.nt(1)}- {non_linear_attr} '
                    f'({pm.getAttr(non_linear_attr)}.')

    return non_linear_attrs
