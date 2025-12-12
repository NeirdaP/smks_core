# Standard Libraries
import os

# Core - Maya
import toolPrint
from smks_core.src.maya.core.file_utils import get_scene_full_path

# Local Relative Imports
from . import get_asset_name


def get_proxy_files():
    balise = toolPrint.toolPrint('CHECK_IF_PROXY_EXISTS')

    # get current asset_name
    print('\n%s Getting scene_full_path...' % (balise))
    scene_full_path = get_scene_full_path()
    print('%s scene_full_path: %s' % (balise, scene_full_path))

    # compute proxy_folder_path
    print('%s Computing proxy_folder_path...' %  (balise))
    asset_path, current_scene_department, scene_name = scene_full_path.rsplit('/', 2)
    print('%s asset_path: %s' %(balise, asset_path))
    print('%s current_scene_department: %s' %(balise, current_scene_department))
    print('%s scene_name: %s' %(balise, scene_name))
    proxy_folder_path = asset_path+'/tmp_fur'
    print('%s proxy_folder_path computed: %s' % (balise, proxy_folder_path))

    # check if a proxy exists for current asset
    print('%s Checking if a proxy folder exists for current proxy_folder_path...' % (balise))
    if not os.path.exists(proxy_folder_path):
        print('%s No Proxy file could be found from proxy_folder_path: %s' % (balise, proxy_folder_path))
        return []
    print('%s Found a proxy folder at location: %s' % (balise, proxy_folder_path))

    print('%s Checking if a proxy file exists at proxy_folder_path...' % (balise))
    proxy_files = []
    for root, folders, files in os.walk(proxy_folder_path):
        for file in files:
            print('%s Found file:  %s' % (balise, file))

            print('%s    %s' % (balise, 'Looking if file is an alembic file...'))

            print('%s        %s' % (balise, 'Getting file extention...'))
            extention = file.split('.')[-1]
            print('%s            %s %s' % (balise, 'extention: ', extention))

            if extention == 'abc':
                print('%s                %s %s %s' % (balise, 'file \'', file, '\' is an alembic file and will be added to proxy_files list...'))
                raw_proxy_file_path = os.path.join(proxy_folder_path,file)
                proxy_file_path = raw_proxy_file_path.replace('\\', '/')
                print('%s                    proxy_file_path: %s' % (balise, proxy_file_path))
                proxy_files.append(proxy_file_path)
                print('%s                    %s %s %s' % (balise, 'proxy_file_path \'', proxy_file_path, '\' added to proxy_files list.'))
    return proxy_files



def import_minuscule_proxy_abc():
    import maya.cmds as cmds
    import maya.mel as mel

    balise = toolPrint.toolPrint('IMPORT_MINUSCULE_PROXY_ABC')

    # get current asset_name
    print('\n%s Getting asset_name...' % (balise))
    asset_name = get_asset_name.get_asset_name()
    print('%s asset_name: %s' % (balise, asset_name))

    # check if a proxy exists for current asset
    print('%s Checking if a proxy exists for current asset...' % (balise))
    proxy_files = get_proxy_files()

    if not len(proxy_files):
        print('%s No Proxy file could be found for asset: %s' % (balise, asset_name))
        return
    else:
        print('\n%s Found %d proxy files to import:' % (balise, len(proxy_files)))
        for proxy_file in proxy_files:
            print('%s     %s' % (balise, proxy_file))

        # compute proxy_loc name
        print('%s Computing proxy locator name...' %  (balise))
        proxy_loc_name = 'C_'+asset_name+'_proxy_loc'
        print('%s Proxy locator name computed: %s' % (balise, proxy_loc_name))

        # check if proxy loc already exists
        if cmds.objExists(proxy_loc_name):
            print('%s A Locator named %s already exists' % (balise, proxy_loc_name))
            proxy_loc = proxy_loc_name
        else:
            proxy_loc = cmds.spaceLocator(n=proxy_loc_name)

        nodes_before_import = cmds.ls(type='transform')         # list all (transform) nodes before import

        for proxy_file in proxy_files:
            print('%s Importing alembic proxy file...' %  (balise))
            AbcImport_command = 'AbcImport -mode import "%s";' % (proxy_file)
            print('%s AbcImport_command: %s' % (balise, AbcImport_command))
            path = mel.eval(AbcImport_command)
            print('%s Imported: %s' %  (balise, path))

        nodes_after_import = cmds.ls(type='transform')          # list all (transform) nodes after import

        imported_nodes = [ node for node in nodes_after_import if node not in nodes_before_import ]     # find the (transform) nodes that were imported

        if len(imported_nodes):

            print('%s imported_nodes:' % balise)
            for imported_node in imported_nodes:
                print('%s    %s' % (balise, imported_node))

            print('%s Parenting imported_nodes to %s' % (balise, proxy_loc))
            cmds.parent(imported_nodes, proxy_loc)

