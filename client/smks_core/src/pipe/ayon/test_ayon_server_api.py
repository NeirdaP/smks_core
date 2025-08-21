import traceback


try:
    import ayon_api

    print(f'\n\nayon version: {ayon_api.__version__}')

    from ayon_api import ServerAPI
    print(f'ServerAPI class: {ServerAPI}')

    from smks_core.src.pipe.ayon.constants import AYON_BASE_URL
    server = ServerAPI(AYON_BASE_URL)
    print(f'ServerAPI instance: {server}')

    projects = server.get_projects()
    print(f'projects: {projects}')
    for project in projects:
        print(f'project: {project}')

    for method in (server.get_folder_by_id, server.get_folder_by_name,
                   server.get_folder_by_path,
                   server.get_folder_ids_with_products,
                   server.get_folder_links, server.get_folder_thumbnail,
                   server.get_folders, server.get_folders_hierarchy,
                   server.get_folders_links, server.get_folders_rest):
        try:
            print(f'\nTesting method: {method.__name__}')
            print(method())
        except Exception as e:
            print(f'\t{e}')
except Exception:
    traceback.print_exc()
