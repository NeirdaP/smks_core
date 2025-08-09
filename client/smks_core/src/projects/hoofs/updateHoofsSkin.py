from smks_core.src.logging.singletons import LOGGER
import maya.cmds

from smks_core.src.maya.nodes.deformers.get import get_connected_deformers
from smks_core.src.maya.nodes.deformers.skin_clusters.utils import copy_skin


def updateHoofsSkin():
    logger = LOGGER.getlogger('|')
    disable_other_deformers = 1

    activate_legs_attr = 'c_root_anim.activateLegs'
    if maya.cmds.objExists(activate_legs_attr) == 0:
        logger.error(
            "activate_legs_attr '{}' doesn't exist".format(activate_legs_attr))
        return

    legs_state = maya.cmds.getAttr(activate_legs_attr)
    if not legs_state:
        maya.cmds.setAttr(activate_legs_attr, 1)

    characters = ['doog','dixie','bigz','noob']
    for char in characters:
        dg.dPrint (2, debug, "char: %s" % (char) )
        meshes = ('body', 'bodyNoLegs')
        for mesh in meshes:
            source_geo = 'generic_%s_geo' % mesh
            destination_geo = '%s_%s_msh' % (char, mesh)


            deformers_to_disable = []
            if disable_other_deformers:
                dg.dPrint (4, debug, "Looking for deformers to disable...")
                deformer_types_to_disable = ('softMod','cluster','blendShape')
                for deformer_type in deformer_types_to_disable:
                    dg.dPrint (5, debug, "Looking for deformers of type: '%s'...\n" % (deformer_type) )


                    source_geo_deformers = get_connected_deformers(item=source_geo, deformer_type=deformer_type)
                    if source_geo_deformers:
                        dg.dPrint (6, debug, "Found %d '%s' deformer(s) on source_geo '%s'" % (len(source_geo_deformers), deformer_type, source_geo))
                        for source_geo_deformer in source_geo_deformers:
                            dg.dPrint (7, debug, source_geo_deformer )
                            deformers_to_disable.append(source_geo_deformer)
                            # dg.dPrint (8, debug, "Disabling source_geo_deformer '%s' on source_geo '%s'...\n" % (source_geo_deformer, source_geo) )


                    destination_geo_deformers = get_connected_deformers(item=destination_geo, deformer_type=deformer_type)
                    if destination_geo_deformers:
                        dg.dPrint (6, debug, "Found %d '%s' deformer(s) on destination_geo '%s'" % (len(destination_geo_deformers), deformer_type, destination_geo))
                        for destination_geo_deformer in destination_geo_deformers:
                            dg.dPrint (7, debug, destination_geo_deformer )
                            deformers_to_disable.append(destination_geo_deformer)
                            # dg.dPrint (8, debug, "Disabling destination_geo_deformer '%s' on destination_geo '%s'...\n" % (destination_geo_deformer, destination_geo) )
                    else:
                        dg.dPrint (6, debug, "No '%s' deformer could be found\n" % deformer_type)

            if deformers_to_disable:
                dg.dPrint (4, debug, "Some deformers are to be disabled.")
                for deformer in deformers_to_disable:
                    dg.dPrint (5, debug, "Disabling '%s'..." % (deformer) )                                     # Disable deformers
                    maya.cmds.setAttr('%s.envelope' % deformer, 0)
                dg.dPrint (4, debug, "\n")

            maya.cmds.refresh()                 # refresh maya to let time for shape modifications to take effect

            dg.dPrint (3, debug, "Copying skin from '%s' to '%s'...\n" % (source_geo, destination_geo) )
            copy_skin(source_geo=source_geo, destination_geo=destination_geo)                                  # Copy Skin


            if deformers_to_disable:
                for deformer in deformers_to_disable:
                    dg.dPrint (5, debug, "Re-Enabling deformer '%s'..." % (deformer) )                                  # Re-Enable deformers
                    maya.cmds.setAttr('%s.envelope' % deformer, 1)
                dg.dPrint (4, debug, "\n")

    maya.cmds.setAttr(activate_legs_attr, legs_state)


updateHoofsSkin()
