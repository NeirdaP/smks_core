import maya.cmds
from smks_core.utils.python import logging_tools

SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


def clean_shaders_from_anim_scene():
    logger = LOGGER.getLogger("smks_core.maya")

    # list every shadingGroups
    logger.debug(
        "{}Listing every surfacing group from the currentScene...".format(
            SPACE))
    shadingGroups = maya.cmds.ls(type="shadingEngine")

    prefix = 'anim_'

    if shadingGroups:
        logger.debug("{}Found shadingGroups:".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            logger.debug(3, debug, shadingGroup)

        # Removing every shader in the current scene
        currentScene_shadingGroups = []
        default_items = ('initialParticleSE', 'initialShadingGroup')

        logger.debug('')
        logger.debug(
            "{}Filtering shadingGroups to keep only current Scene surfacing "
            "groups...".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            if len(shadingGroup.split(':')) > 1:
                logger.debug(
                    "{}Namespace detected on '{}': Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup in default_items:
                logger.debug(
                    "{}Shading Group '{}' is a default item: Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup.startswith(prefix):
                logger.debug(
                    "{}Shading Group '{}' is an exception: Ignored."
                    .format(SPACE * 4, shadingGroup))
            else:
                logger.debug(
                    "{}no Namespace on '{}'".format(SPACE * 4, shadingGroup)
                )
                currentScene_shadingGroups.append(shadingGroup)

        if currentScene_shadingGroups:
            logger.debug('')
            logger.debug(
                "{}currentScene_shadingGroups: {}"
                .format(SPACE * 3, currentScene_shadingGroups)
            )
            for shadingGroup in shadingGroups:
                logger.debug(4, debug, shadingGroup)

            logger.debug('')
            logger.debug(
                "{}Found some shadingGroups in current scene. Removing them..."
                .format(SPACE * 3))
            for currentScene_shadingGroup in currentScene_shadingGroups:
                # get associated shader
                shader = maya.cmds.listConnections(
                    '{}.surfaceShader'
                    .format(currentScene_shadingGroup, s=True, p=False)
                )
                maya.cmds.delete(shader)
                maya.cmds.delete(currentScene_shadingGroup)

            # list every reference in the scene
            logger.debug(
                "{}Getting every reference from the scene...".format(
                    SPACE * 3))
            references = maya.cmds.ls(type="reference")

            if references:
                shared_reference_node = 'sharedReferenceNode'
                if shared_reference_node in references:
                    logger.debug(
                        "{}Removing  '{}' from the references..."
                        .format(SPACE * 5, shared_reference_node)
                    )
                    references.remove(shared_reference_node)

            if references:
                logger.debug(
                    "Found '{}' references:".format(SPACE * 4, len(references))
                )

                logger.debug('')
                logger.debug(
                    "{}Looking for 'disconnectAttr' edit commands "
                    "on each reference...".format(SPACE * 6))
                i = 1
                for reference in references:
                    logger.debug('')
                    logger.debug(
                        "{}Treating Reference ({}/{}): '{}'..."
                        .format(SPACE * 7, i, len(references), reference))

                    disconnectAttr_edit_commands = maya.cmds.referenceQuery(
                        reference,
                        editCommand='disconnectAttr',
                        en=True,
                        fld=True,
                        scs=True)
                    if len(disconnectAttr_edit_commands):
                        logger.debug(
                            "{}Found '{}' disconnectAttr_edit_command(s) on "
                            "reference '{}': ".format(
                                SPACE * 8, len(disconnectAttr_edit_commands),
                                reference))
                        for disc_edit_cmd in disconnectAttr_edit_commands:
                            logger.debug('{}'.format(SPACE * 9, disc_edit_cmd))

                        logger.debug(
                            "{}Checking the reference's load state...".format(
                                SPACE * 8))
                        load_state = maya.cmds.referenceQuery(
                            reference, isLoaded=True)
                        logger.debug(
                            "{}Load State: {}".format(SPACE * 8, load_state))

                        filename = maya.cmds.referenceQuery(
                            reference, filename=True)
                        logger.debug(
                            "filename: {}".format(SPACE * 8, filename))

                        if load_state:
                            logger.debug(
                                "{}Reference is currently loaded. Unloading it"
                                "...".format(SPACE * 9))

                            # unload the reference
                            maya.cmds.file(unloadReference=reference)

                        logger.debug(
                            "{}Removing every 'disconnectAttr' reference edits"
                            " from the reference...".format(SPACE * 8))

                        # Removing every 'disconnectAttr' reference edits
                        maya.cmds.referenceEdit(
                            reference, editCommand='disconnectAttr',
                            removeEdits=True, fld=True, scs=True)

                        if load_state:
                            # re-load the reference
                            logger.debug(
                                "{}Reference was previously loaded. "
                                "Reloading it...".format(SPACE * 9))
                            maya.cmds.file(loadReference=reference)
                    else:
                        logger.debug(
                            "{}No disconnectAttr_edit_commands were found on "
                            "reference '{}'. Skipped. ".format(
                                SPACE * 8, reference))
                    i += 1
            else:
                logger.debug(
                    "{}No reference found in the scene.".format(SPACE * 4))
        else:
            logger.debug(
                "{}No surfacing groups were found in current scene.".format(
                    SPACE * 4))

    logger.debug("{}clean_shaders_from_anim_scene done.".format(SPACE))

    maya.cmds.headsUpMessage(
        'Shaders has been removed and cleaned from current scene.')
    return True
