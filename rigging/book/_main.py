from smks_core.utils.maya import files
from smks_core.logging import LOGGER
import pymel.core as pm
import os


def offset_bookmarks(anim, i, pages):
    half = 105
    size = 2 * half
    step = size / pages

    pm.select(anim.cv[0:6], r=True)
    pm.move(0, 0, -half, r=True)
    pm.move(0, 0, step * i)


def run(page_model, pages=3, direction=(0, 1, 0), reference=False):
    LOGGER.info('Running book rig...')
    global_controller = 'c_traj_anim'
    page_offset = 0.01

    for i in range(pages):
        namespace = 'page{}'.format(i)
        LOGGER.info('namespace: {}'.format(namespace))
        if reference:
            LOGGER.info('Referencing File...')
            files.reference_file(page_model, namespace=namespace)
            separator = ':'
        else:
            LOGGER.info('Importing File...')
            pm.importFile(page_model, renameAll=True, rpr=namespace)
            separator = '_'

        LOGGER.info('separator: {}'.format(separator))
        grp = pm.PyNode('{}{}grp'.format(namespace, separator))
        offset_value = [page_offset * (i + 1) * _ for _ in direction]
        grp.t.set(offset_value)

        for part in ('base', 'tip'):
            pm.connectAttr(
                '{}.{}'.format(
                    global_controller, part), '{}{}{}_bend_adl.input2'.format(
                        namespace, separator, part), f=True)


def q97_rig():
    asset = 'ComicBookJLA01'
    version = 'v0003'
    path = os.path.join(
        'M:',
        os.path.sep,
        'PRISM_PROJECTS',
        'Q97',
        '03_Production',
        'Assets',
        'Props',
        asset,
        'Export',
        'page',
        version,
        '{}_page_{}.ma'.format(asset, version),
    )
    run(page_model=path, pages=48)
