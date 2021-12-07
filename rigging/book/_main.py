from smks_core.utils.maya import files
import pymel.core as pm


def run(page_model, pages=3, direction=(0, 1, 0)):
    global_controller = 'c_traj_anim'
    page_offset = 0.01
    for i in range(pages):
        namespace = 'page{}'.format(i)
        files.reference_file(page_model, namespace=namespace)
        grp = pm.PyNode('{}:grp'.format(namespace))
        offset_value = [page_offset * i * _ for _ in direction]
        grp.t.set(offset_value)

        for part in ('base', 'tip'):
            pm.connectAttr(
                '{}.{}'.format(
                    global_controller, part), '{}:{}_bend_adl.input2'.format(
                        namespace, part), f=True)


def q97_rig():
    run(page_model="P:/KABARET_PROJECTS/QUICK/AWAY/Users/simonreynaud/Q97/magazine/page_rig.ma", pages=24)
