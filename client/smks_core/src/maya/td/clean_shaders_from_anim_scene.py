import maya.cmds
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


def clean_shaders_from_anim_scene():

    # list every shadingGroups
    LOGGER.debug(
        "{}Listing every surfacing group from the currentScene...".format(
            SPACE))
    shadingGroups = maya.cmds.ls(type="shadingEngine")

    prefix = 'anim_'

    if shadingGroups:
        LOGGER.debug("{}Found shadingGroups:".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            LOGGER.debug(3, debug, shadingGroup)

        # Removing every shader in the current scene
        currentScene_shadingGroups = []
        default_items = ('initialParticleSE', 'initialShadingGroup')

        LOGGER.debug('')
        LOGGER.debug(
            "{}Filtering shadingGroups to keep only current Scene surfacing "
            "groups...".format(SPACE * 2))
        for shadingGroup in shadingGroups:
            if len(shadingGroup.split(':')) > 1:
                LOGGER.debug(
                    "{}Namespace detected on '{}': Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup in default_items:
                LOGGER.debug(
                    "{}Shading Group '{}' is a default item: Ignored."
                    .format(SPACE * 4, shadingGroup))
            elif shadingGroup.startswith(prefix):
                LOGGER.debug(
                    "{}Shading Group '{}' is an exception: Ignored."
                    .format(SPACE * 4, shadingGroup))
            else:
                LOGGER.debug(
                    "{}no Namespace on '{}'".format(SPACE * 4, shadingGroup)
                )
                currentScene_shadingGroups.append(shadingGroup)

        if currentScene_shadingGroups:
            LOGGER.debug('')
            LOGGER.debug(
                "{}currentScene_shadingGroups: {}"
                .format(SPACE * 3, currentScene_shadingGroups)
            )
            for shadingGroup in shadingGroups:
                LOGGER.debug(4, debug, shadingGroup)

            LOGGER.debug('')
            LOGGER.debug(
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
            LOGGER.debug(
                "{}Getting every reference from the scene...".format(
                    SPACE * 3))
            references = maya.cmds.ls(type="reference")

            if references:
                shared_reference_node = 'sharedReferenceNode'
                if shared_reference_node in references:
                    LOGGER.debug(
                        "{}Removing  '{}' from the references..."
                        .format(SPACE * 5, shared_reference_node)
                    )
                    references.remove(shared_reference_node)

            if references:
                LOGGER.debug(
                    "Found '{}' references:".format(SPACE * 4, len(references))
                )

                LOGGER.debug('')
                LOGGER.debug(
                    "{}Looking for 'disconnectAttr' edit commands "
                    "on each reference...".format(SPACE * 6))
                i = 1
                for reference in references:
                    LOGGER.debug('')
                    LOGGER.debug(
                        "{}Treating Reference ({}/{}): '{}'..."
                        .format(SPACE * 7, i, len(references), reference))

                    disconnectAttr_edit_commands = maya.cmds.referenceQuery(
                        reference,
                        editCommand='disconnectAttr',
                        en=True,
                        fld=True,
                        scs=True)
                    if len(disconnectAttr_edit_commands):
                        LOGGER.debug(
                            "{}Found '{}' disconnectAttr_edit_command(s) on "
                            "reference '{}': ".format(
                                SPACE * 8, len(disconnectAttr_edit_commands),
                                reference))
                        for disc_edit_cmd in disconnectAttr_edit_commands:
                            LOGGER.debug('{}'.format(SPACE * 9, disc_edit_cmd))

                        LOGGER.debug(
                            "{}Checking the reference's load state...".format(
                                SPACE * 8))
                        load_state = maya.cmds.referenceQuery(
                            reference, isLoaded=True)
                        LOGGER.debug(
                            "{}Load State: {}".format(SPACE * 8, load_state))

                        filename = maya.cmds.referenceQuery(
                            reference, filename=True)
                        LOGGER.debug(
                            "filename: {}".format(SPACE * 8, filename))

                        if load_state:
                            LOGGER.debug(
                                "{}Reference is currently loaded. Unloading it"
                                "...".format(SPACE * 9))

                            # unload the reference
                            maya.cmds.file(unloadReference=reference)

                        LOGGER.debug(
                            "{}Removing every 'disconnectAttr' reference edits"
                            " from the reference...".format(SPACE * 8))

                        # Removing every 'disconnectAttr' reference edits
                        maya.cmds.referenceEdit(
                            reference, editCommand='disconnectAttr',
                            removeEdits=True, fld=True, scs=True)

                        if load_state:
                            # re-load the reference
                            LOGGER.debug(
                                "{}Reference was previously loaded. "
                                "Reloading it...".format(SPACE * 9))
                            maya.cmds.file(loadReference=reference)
                    else:
                        LOGGER.debug(
                            "{}No disconnectAttr_edit_commands were found on "
                            "reference '{}'. Skipped. ".format(
                                SPACE * 8, reference))
                    i += 1
            else:
                LOGGER.debug(
                    "{}No reference found in the scene.".format(SPACE * 4))
        else:
            LOGGER.debug(
                "{}No surfacing groups were found in current scene.".format(
                    SPACE * 4))

    LOGGER.debug("{}clean_shaders_from_anim_scene done.".format(SPACE))

    maya.cmds.headsUpMessage(
        'Shaders has been removed and cleaned from current scene.')
    return True
