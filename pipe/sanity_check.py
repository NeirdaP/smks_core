"""Sanity_check module."""
import maya.cmds as mc
from smks_core.pipe import lib

MSH_GRP = str(lib.MSH_GRP)
VRAY_ATTR = str(lib.VRAY_ATTR)


def check_bksn(bksn_name):
    if not mc.ls(bksn_name, typ='objectSet'):
        raise RuntimeError("No objectSet nammed '{}' could be found.".format(
            bksn_name))
    if not mc.sets(bksn_name, q=True):
        raise RuntimeError("'{}' set is empty.".format(bksn_name))


def check_msh_grp():
    if not mc.ls(MSH_GRP):
        raise RuntimeError("No '{}' found.".format(MSH_GRP))

    if not mc.ls(MSH_GRP, typ='transform'):
        raise RuntimeError(
            "'{}' should be of type 'transform'".format(MSH_GRP))


def check_vray_user_attr():
    if not mc.ls('.'.join([MSH_GRP, VRAY_ATTR])):
        raise RuntimeError("No '{}' on '{}'.".format(VRAY_ATTR, MSH_GRP))
