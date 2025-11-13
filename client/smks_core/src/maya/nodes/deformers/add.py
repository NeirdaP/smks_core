from maya import cmds


def add_wrap(deformed_geo, name='new_wrap#'):
    """Add a wrap deformer to deform given geometry."""
    # Create Wrap deformer
    wrap = cmds.deformer(deformed_geo, type='wrap', name=name)[0]

    settings = (
        (('shirt_msh2Shape', 'worldMatrix[0]'), 'geomMatrix'),
        (('cloth_wrap_geo', 'dropoff'), 'dropoff[0]'),
        (('cloth_wrap_geoBaseShape', 'worldMesh[0]'), 'basePoints[0]'),
        (('cloth_wrap_geo', 'inflType'), 'inflType[0]'),
        (('cloth_wrap_geo', 'smoothness'), 'smoothness[0]'),
        (('cloth_wrap_geoShape', 'worldMesh[0]'), 'driverPoints[0]'),
    )
    for (node, src_attr), dest_attr in settings:
        cmds.connectAttr(f'{node}.{src_attr}', f'{wrap}.{dest_attr}')
    return wrap


def add_ffd_deformer(geometries):
    raise NotImplementedError('Please implement first.')
