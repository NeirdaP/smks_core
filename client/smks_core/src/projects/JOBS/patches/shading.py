import pymel.core as pm

def show_shad_root_grp_children():
    for item in pm.listRelatives('|shad_root_grp', ad=True):
        item.v.set(True)
