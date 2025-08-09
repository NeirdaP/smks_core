import maya.cmds


def chech_patch_cox_antillaise(traj_controller=None, eye_controller=None):
    test_value = 0.1
    default_value = 1.0
    traj_controller_scale_attribute = '{}.masterScale'.format(traj_controller)
    if not maya.cmds.objExists(traj_controller_scale_attribute):
        raise NameError(
            'no object matches name {}'
            .format(traj_controller_scale_attribute))

    maya.cmds.setAttr(traj_controller_scale_attribute, test_value)

    scale_value = maya.cmds.xform(eye_controller, q=True, ws=True, s=True)
    print(scale_value)

    test_value_list = [test_value, test_value, test_value]

    if scale_value != test_value_list:
        print("Patch Needed!")
        maya.cmds.setAttr(traj_controller_scale_attribute, default_value)
        return 1
    else:
        print("No need to Patch!")
        maya.cmds.setAttr(traj_controller_scale_attribute, default_value)
        return 0


def patch_cox_antillaise():
    traj_controller = 'c_traj_anim'
    eye_controller = 'c_eye_anim_null'
    if not maya.cmds.objExists(traj_controller):
        raise NameError('no object matches name {}'.format(traj_controller))

    if not maya.cmds.objExists(eye_controller):
        raise NameError('no object matches name {}'.format(eye_controller))

    if chech_patch_cox_antillaise(
            traj_controller=traj_controller,
            eye_controller=eye_controller):
        print("Parenting eye_controller {} to traj_controller {}".format(
            eye_controller, traj_controller))
        maya.cmds.parent(eye_controller, traj_controller)
        if chech_patch_cox_antillaise(
                traj_controller=traj_controller,
                eye_controller=eye_controller):
            raise RuntimeError("Patch failed")
        else:
            print('Patch Done.')


# patch_cox_antillaise()
# try:
#     from maya_tools.supa.lib.py_tools.minuscule2 import patch_cox_antillaise
#     reload(patch_cox_antillaise)


#     patch_cox_antillaise.patch_cox_antillaise()


# except Exception:
#     import traceback
#     traceback.print_exc()
