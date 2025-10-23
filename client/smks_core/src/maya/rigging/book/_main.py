import os

import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.core.file_utils import reference_file
from smks_core.src.maya.core.file_paths import get_maya_path


def offset_bookmark(anim, i, pages):
    half = 105
    size = 2 * half
    step = size / pages

    pm.select(anim.cv[0:6], r=True)
    pm.move(0, 0, -half, r=True)
    pm.move(0, 0, step * i)


def run(page_model, pages=3, direction=(0, 1, 0), reference=False,
        asset='ComicBookJLA01'):
    default_asset = 'ComicBookJLA01'
    LOGGER.info('Running book rig...')
    global_controller = 'c_traj_anim'
    # page_offset = 0.01
    page_step = 0.47 / pages
    map_number = 3
    for i in range(pages):
        namespace = f'page{i + 1}'
        LOGGER.info(f'namespace: {namespace}')
        if reference:
            LOGGER.info('Referencing File...')
            reference_file(page_model, namespace=namespace)
            separator = ':'
        else:
            LOGGER.info('Importing File...')
            pm.importFile(page_model, renameAll=True, rpr=namespace)
            separator = '_'
        # anim_name = '{}{}anim'.format(namespace, separator)
        # LOGGER.info('anim_name: {}'.format(anim_name))
        # anim = pm.PyNode(anim_name)
        # offset_bookmark(anim, i, pages)
        LOGGER.info('separator: {}'.format(separator))

        for j in (1, 2):
            k = 1 if '01' in asset else 3
            file_attr = pm.PyNode(f'{namespace}{separator}file{j}.fileTextureName')
            digit = '{:0>4}'.format(map_number + i + j - 1)
            path = os.path.join('M:', os.path.sep,
                                'PRISM_PROJECTS', 'Q97', '03_Production',
                                'Assets', 'Props', default_asset, 'Textures',
                                f'{asset}_img',
                                f'FLOPPY 0{k}_QUICK_VF_page-{digit}.jpg')
            maya_path = get_maya_path(path)
            LOGGER.info(f'Setting attribute: {file_attr} to maya_path '
                        f'{maya_path}')
            file_attr.set(maya_path)

        # setAttr -type "string" page1_file2.fileTextureName "M:/PRISM_PROJECTS/Q97/03_Production/Assets/Props/ComicBookJLA01/Textures/ComicBookJLA01_img/FLOPPY 01_QUICK_VF_page-0006.jpg";
        # setAttr -type "string" page1_file1.fileTextureName "M:/PRISM_PROJECTS/Q97/03_Production/Assets/Props/ComicBookJLA01/Textures/ComicBookJLA01_img/FLOPPY 01_QUICK_VF_page-0005.jpg";

        grp = pm.PyNode(f'{namespace}{separator}grp')
        page_offset = [page_step * (pages - i) * _ for _ in direction]
        grp.t.set(page_offset)

        for part in ('base', 'tip'):
            pm.connectAttr(f'{global_controller}.{part}',
                           f'{namespace}{separator}{part}_bend_adl.input2', f=True)


def q97_rig(pages, asset='ComicBookJLA01'):
    version = 'v0003'
    default_asset = 'ComicBookJLA01'
    path = os.path.join('M:', os.path.sep,
                        'PRISM_PROJECTS',
                        'Q97',
                        '03_Production',
                        'Assets',
                        'Props',
                        default_asset,
                        'Export',
                        'page',
                        version,
                        f'{default_asset}_page_{version}.ma')
    run(page_model=path, pages=pages, asset=asset)


def get_map_digit(i, offset=0, first_page_number=3):
    return '{:0>4}'.format(first_page_number + i + offset)


def adapt_maps(asset='marsuBook01', file_nodes=[], props_folder=None,
               first_page_number=3):

    if not props_folder:
        props_folder = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS',
                                    'QUIC', 'ASSETS', 'PROPS')

    if not file_nodes:
        file_nodes = pm.ls('page*_file?')

    for i, file_node in enumerate(file_nodes):
        print(file_node)
        if 'file1' in file_node.name():
            # verso
            offset = 1
        elif 'file2' in file_node.name():
            # recto
            offset = -1
        else:
            offset = 0
        digit = get_map_digit(
            i, offset=offset, first_page_number=first_page_number)
        file_attr = pm.PyNode(f'{file_node}.fileTextureName')
        map_folder = os.path.join(props_folder, asset, 'sources')
        path = os.path.join(map_folder, f'FLOPPY 03_QUICK_VF_page-{digit}.jpg')
        maya_path = get_maya_path(path)
        LOGGER.info(f'Setting attribute: {file_attr} to maya_path {maya_path}')
        file_attr.set(maya_path)
