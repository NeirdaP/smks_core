from maya import mel, cmds

from smks_core.src.smks_utils.logging import LOGGER


def rig_particles(items):
    if not items:
        raise RuntimeError('please provide some items.')

    cmds.undoInfo(openChunk=True)
    try:
        particles = []
        particle_shapes = []

        for item in items:
            pos = cmds.xform(item, ws=True, q=True, t=True)
            name = '{}_ptc'.format(item)
            new_particle, new_particle_shape = cmds.nParticle(
                p=[pos, ], c=1, n=name)
            LOGGER.debug('new_particle: {}'.format(new_particle))
            LOGGER.debug('new_particle_shape: {}'.format(new_particle_shape))

            particles.append(new_particle)
            particle_shapes.append(new_particle_shape)

            cmds.setAttr('{}.blobbyRadiusScale'.format(new_particle_shape), 40)

        LOGGER.debug('particles: {}'.format(particles))
        cmds.select(particles, r=True)

        mel.eval('particleToPoly;')

    finally:
        cmds.undoInfo(closeChunk=True)
