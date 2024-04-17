import os

import pymel.core as pm

import smks_core.maya.paths
from smks_core.maya import files
from smks_core.logging import LOGGER
from smks_core.pipe import path_tools


def offset_bookmark(anim, i, pages):
    half = 105
    size = 2 * half
    step = size / pages

    pm.select(anim.cv[0:6], r=True)
    pm.move(0, 0, -half, r=True)
    pm.move(0, 0, step * i)


def run(
        page_model, pages=3, direction=(0, 1, 0), reference=False,
        asset='ComicBookJLA01'):
    default_asset = 'ComicBookJLA01'
    LOGGER.info('Running book rig...')
    global_controller = 'c_traj_anim'
    # page_offset = 0.01
    page_step = 0.47 / pages
    map_number = 3
    for i in range(pages):
        namespace = 'page{}'.format(i + 1)
        LOGGER.info('namespace: {}'.format(namespace))
        if reference:
            LOGGER.info('Referencing File...')
            files.reference_file(page_model, namespace=namespace)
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
            file_attr = pm.Attribute(
                '{}{}file{}.fileTextureName'.format(namespace, separator, j))
            digit = '{:0>4}'.format(map_number + i + j - 1)
            path = os.path.join(
                'M:', os.path.sep,
                'PRISM_PROJECTS', 'Q97', '03_Production',
                'Assets', 'Props', default_asset, 'Textures',
                '{}_img'.format(asset),
                'FLOPPY 0{}_QUICK_VF_page-{}.jpg'.format(k, digit))
            maya_path = smks_core.maya.paths.get_maya_path(path)
            LOGGER.info('Setting attribute: {} to maya_path {}'.format(
                file_attr, maya_path))
            file_attr.set(maya_path)

        # setAttr -type "string" page1_file2.fileTextureName "M:/PRISM_PROJECTS/Q97/03_Production/Assets/Props/ComicBookJLA01/Textures/ComicBookJLA01_img/FLOPPY 01_QUICK_VF_page-0006.jpg";
        # setAttr -type "string" page1_file1.fileTextureName "M:/PRISM_PROJECTS/Q97/03_Production/Assets/Props/ComicBookJLA01/Textures/ComicBookJLA01_img/FLOPPY 01_QUICK_VF_page-0005.jpg";

        grp = pm.PyNode('{}{}grp'.format(namespace, separator))
        page_offset = [page_step * (pages - i) * _ for _ in direction]
        grp.t.set(page_offset)

        for part in ('base', 'tip'):
            pm.connectAttr(
                '{}.{}'.format(
                    global_controller, part), '{}{}{}_bend_adl.input2'.format(
                        namespace, separator, part), f=True)


def q97_rig(pages, asset='ComicBookJLA01'):
    version = 'v0003'
    default_asset = 'ComicBookJLA01'
    path = os.path.join(
        'M:',
        os.path.sep,
        'PRISM_PROJECTS',
        'Q97',
        '03_Production',
        'Assets',
        'Props',
        default_asset,
        'Export',
        'page',
        version,
        '{}_page_{}.ma'.format(default_asset, version),
    )
    run(page_model=path, pages=pages, asset=asset)


def get_map_digit(i, offset=0, first_page_number=3):
    return '{:0>4}'.format(first_page_number + i + offset)


def adapt_maps(asset='marsuBook01', file_nodes=[], props_folder=None,
               first_page_number=3):

    if not props_folder:
        props_folder = os.path.join(
            'M:', os.path.sep, 'KABARET_PROJECTS', 'QUIC', 'ASSETS', 'PROPS')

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
        file_attr = pm.Attribute('{}.fileTextureName'.format(file_node))
        map_folder = os.path.join(props_folder, asset, 'sources')
        path = os.path.join(
            map_folder, 'FLOPPY 03_QUICK_VF_page-{}.jpg'.format(digit))
        maya_path = smks_core.maya.paths.get_maya_path(path)
        LOGGER.info('Setting attribute: {} to maya_path {}'.format(file_attr,
                                                                   maya_path))
        file_attr.set(maya_path)
