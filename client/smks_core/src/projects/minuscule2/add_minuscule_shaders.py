import os

from maya_tools.src.lib.py_tools._archive.toolPrint import toolPrint

from smks_core.src.maya.core.nodes.dg.shader_utils import (
    connect_file_to_shader, remove_all_shaders)
from smks_core.src.pymel.core.utils import assign_lambert
from smks_core.src.projects.minuscule2.get_asset_name import get_asset_name
from smks_core.src.smks_utils.logging import LOGGER


def recognize_mesh_by_name(mesh_names, meshes):
    # balise to display before evey print
    balise = toolPrint('RECOGNIZE_MESH_BY_NAME')
    debug = 0

    LOGGER.info(1, debug,  'mesh_names: %s' % (mesh_names,) )
    LOGGER.info(1, debug,  'meshes: %s' % (meshes,) )

    if not len(mesh_names):
        LOGGER.info(2, debug,  'Unable to recognize mesh because mesh_names is empty.')
        return []

    recognized_meshes= []
    for mesh_name in mesh_names:
        recognized_meshes_from_name = [ mesh for mesh in meshes if mesh_name in mesh ]
        LOGGER.info(2, debug,  'recognized_meshes_from_name:' )
        for m in recognized_meshes_from_name:
            LOGGER.info(3, debug,  'recognized_mesh_from_name: %s' % (m,) )
            recognized_meshes.append(m)

    LOGGER.info(1, debug,  'recognized_meshes:' )
    for recognized_mesh in recognized_meshes:
        LOGGER.info(2, debug,  'recognized_mesh: %s' % (recognized_mesh,) )
    return recognized_meshes



def add_minuscule_shaders():
    import maya.cmds as cmds

    balise = toolPrint.toolPrint('ADD_MINUSCULE_SHADERS')       # balise to display before evey print

    debug = 1

    ### Add Shader ###
    LOGGER.info(1, debug,  'Adding Shader...' )

    cmds.currentTime(0)
    cmds.select(clear=True)
    LOGGER.info(1, debug,  'Looking for meshes in the scene...')
    meshes = cmds.ls( typ="mesh" )      # list anim_curves (only time typed curves to avoid drivenKey removal)


    if len(meshes):
        LOGGER.info(2, debug,  'Detected meshes: ')
        for mesh in meshes:
            LOGGER.info(3, debug, mesh)

        # ASSET NAME
        asset_name = str(get_asset_name())

        # DO NOT INCLUDE EYES MEANT TO USE the  CGFX SHADER
        eye_cgfx_shader = recognize_mesh_by_name(('eye_geo',), meshes)
        if eye_cgfx_shader:
            LOGGER.info(3, debug, 'Do not update shader for eyes because they need the CGFX SHADER')
            LOGGER.info(3, debug, 'Check if CGFX SHADER exists and is connected to the eyes.')
            LOGGER.info(3, debug, 'Removind Eyes from the list')
            for m in eye_cgfx_shader:
                meshes.remove(m)


        # REMOVE ALL SHADERS
        remove_all_shaders()
        # ASSISGN LAMBERT TO MESHES
        main_shader = assign_lambert(meshes, asset_name+'_main')


        # UPDATE EYES
        if not eye_cgfx_shader:
            eyeGlobeMeshes = recognize_mesh_by_name(('eyeGlobe', 'yeux', 'eyeChoroid', 'oeilPoly', '_eye_', '_oeil_', 'ornea'), meshes)
            eyePupilMeshes = recognize_mesh_by_name(('eyePupil', 'eyePupil'), meshes)
            eyeRetinaMeshes = recognize_mesh_by_name(('eyeRetina', 'eyeRetine'), meshes)
            eyeLensMeshes = recognize_mesh_by_name(('eyeLens', 'eyeCorne'), meshes)


            # creating a new lambert shader for eyes
            if not main_shader:
                LOGGER.info(4, debug,  'main_shader shader was not created (%s)' % (main_shader,) )
                return

            LOGGER.info(3, debug,  'Modifying %s\'s color...' % (main_shader,) )
            cmds.setAttr(main_shader+'.color', 0.5, 0.5, 0.5 , type='double3')                                      #apply color to shading_node


            if len(eyeGlobeMeshes):
                LOGGER.info(4, debug,  'Detected eyeGlobeMeshes: ')
                for mesh in eyeGlobeMeshes:
                    LOGGER.info(5, debug, mesh)
                eyeGlobe_shader = assign_lambert(eyeGlobeMeshes, asset_name+'_eyeGlobe')          # creating a new lambert shader for eyes

                LOGGER.info(4, debug,  'Modifying %s\'s color...' % (eyeGlobe_shader,) )
                set_to_black = 0
                patterns = ('bruce_de_nice', 'araignee_poilue', 'moustique_antillais')
                for pattern in patterns:
                    if pattern in asset_name:
                        set_to_black = 1

                if set_to_black == 1:
                    cmds.setAttr(eyeGlobe_shader+'.color', 0, 0, 0 ,type='double3')                                     #apply black color to shading_node
                else:
                    cmds.setAttr(eyeGlobe_shader+'.color', 1, 1, 1 ,type='double3')                                     #apply white color to shading_node

            if len(eyePupilMeshes):
                LOGGER.info(4, debug,  'Detected eyePupilMeshes:')
                for mesh in eyePupilMeshes:
                    LOGGER.info(5, debug, mesh)
                eyePupil_shader = assign_lambert(eyePupilMeshes, asset_name+'_eyePupil')          # creating a new lambert shader for eyes

                LOGGER.info(4, debug,  'Modifying %s\'s color...' % (eyePupil_shader,) )
                cmds.setAttr(eyePupil_shader+'.color', 0, 0, 0 ,type='double3')                                     #apply color to shading_node


            if len(eyeRetinaMeshes):
                LOGGER.info(4, debug,  'Detected eyeRetinaMeshes:')
                for mesh in eyeRetinaMeshes:
                    LOGGER.info(5, debug,  mesh)
                eyeRetina_shader = assign_lambert(eyeRetinaMeshes, asset_name+'_eyeRetina')       # creating a new lambert shader for retina

                LOGGER.info(4, debug, 'Modifying %s\'s color...' % (eyeRetina_shader,) )
                cmds.setAttr(eyeRetina_shader+'.color', 0, 0, 0 ,type='double3')                                    #apply color to shading_node

            if len(eyeLensMeshes):
                LOGGER.info(4, debug,  'Detected eyeLensMeshes:')
                for mesh in eyeLensMeshes:
                    LOGGER.info(5, debug, mesh)
                eyeLens_shader = assign_lambert(eyeLensMeshes, asset_name+'_eyeLens')             # creating a new lambert shader for retina

                LOGGER.info(4, debug,  'Modifying %s\'s transparency...' % (eyeLens_shader,) )
                cmds.setAttr(eyeLens_shader+'.transparency', 1, 1, 1 ,type='double3')                               #apply color to shading_node



        ### Looking for Texture File at maps_folder_path ###
        # maps_folder_path = 'M:/KABARET_PROJECTS/MINUS/WORK/Bank/assets/'+asset_name+'/maps'     # maps_folder_path to look through for maps
        maps_folder_path = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS', 'MINUS', 'WORK', 'Bank', 'assets', asset_name, 'maps')     # maps_folder_path to look through for maps

        ### get content of the maps_folder_path ###
        LOGGER.info(2, debug, 'Looking for texture files through maps_folder_path...')
        if debug:
            LOGGER.info(3, debug,  maps_folder_path)

        all_maps = []
        diffuse_maps = []
        for root, folders, files in os.walk(maps_folder_path):
            for file in files:
                LOGGER.info(4, debug,  'Found file: %s' % (file,) )

                LOGGER.info(5, debug,  'Looking if file is a map by getting file extention...')

                extention = file.split('.')[-1]
                LOGGER.info(5, debug,  'extention: %s' % (extention,) )

                common_map_extentions = ['jpg','tif', 'tiff', 'gif', 'png']              ## detected default map extentions - ignoring exr

                if extention in common_map_extentions:

                    LOGGER.info(6, debug,  "file '%s' is a map and will be added to a maps list..." % (file,) )
                    if '_diffuse.' in file:
                        LOGGER.info(7, debug,  "Adding file '%s' to diffuse_maps list." % (file,) )
                        diffuse_maps.append(file)
                    else:
                        all_maps.append(file)
                        LOGGER.info(7, debug,  "Adding file '%s' to all_maps list." % (file,) )


        maps = []
        if diffuse_maps:
            maps = diffuse_maps                 # get preferably diffuse maps
        else:
            maps = all_maps                     #otherwise get any map found

        maps_amount = len(maps)
        if maps_amount:
            LOGGER.info(3, debug,  'found_maps:')
            for found_map in maps:
                LOGGER.info(4, debug, found_map)

            best_map = maps_folder_path+'/'+maps[0]
            LOGGER.info(3, debug,  'best_map: %s' % (best_map,) )

            LOGGER.info(3, debug,  "texture_file found: '%s'" % (best_map,) )
            connect_file_to_shader(asset_name, main_shader, best_map, maps_amount)

        else:
            LOGGER.info(3, debug,  "No map found...")


        LOGGER.info(2, debug,  'Shader Added.\n')

    else:
        LOGGER.info(2, debug,  '')
        return None
