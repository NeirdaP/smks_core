from smks_core.src.smks_utils.logging import LOGGER
import maya.cmds as mc
from maya import mel


def rig_particles(items):
    if not items:
        raise RuntimeError('please provide some items.')

    mc.undoInfo(openChunk=True)
    try:
        particles = []
        particle_shapes = []

        for item in items:
            pos = mc.xform(item, ws=True, q=True, t=True)
            name = '{}_ptc'.format(item)
            new_particle, new_particle_shape = mc.nParticle(
                p=[pos, ], c=1, n=name)
            LOGGER.debug('new_particle: {}'.format(new_particle))
            LOGGER.debug('new_particle_shape: {}'.format(new_particle_shape))

            particles.append(new_particle)
            particle_shapes.append(new_particle_shape)

            mc.setAttr('{}.blobbyRadiusScale'.format(new_particle_shape), 40)

        LOGGER.debug('particles: {}'.format(particles))
        mc.select(particles, r=True)

        mel.eval('particleToPoly;')

    finally:
        mc.undoInfo(closeChunk=True)
