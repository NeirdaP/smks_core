# coding:utf-8
"""
    :module: resetAttr.py
    :description: Reset attribute values of given objects, store extra reset values
    :author: Michel 'Mitch' Pecqueur
    :date: 2017.02

# Reset selected controls (also works on sets of controls)
import resetAttr as ra
ra.reset_attr()
"""

from collections import OrderedDict
import fnmatch

from maya import cmds


def reset_attr(objs=(), kw='reset_', kwpos='prefix', fromsel=True, shapes=True, ignore='rotateOrder', gpufix=True,
               force_ud=False):
    """
    Reset attribute values of given objects
    :param list objs: List of objects or attributes
    :param str kw: User value keyword to look for
    :param str kwpos: Keyword position, 'prefix' or 'suffix'
    :param bool fromsel: Get objects from current selection
    :param str or list ignore: Attributes to bypass when resetting
    :param force_ud: Force reset of user defined attributes even when not keyable
    :param bool shapes: Act also on shape attributes
    :param bool gpufix: Re-evaluate blendshape nodes to alleviate refresh problems since maya 2018
    :return:
    """
    sel = cmds.ls(sl=1)
    if fromsel:
        cmds.select(sel, r=1)
        objs = cmds.ls(sl=1)
        if shapes:
            shp = cmds.listRelatives(objs, s=1, ni=1, pa=1) or []
            objs.extend(shp)

    ignore = as_list(ignore)

    for obj in objs:
        if '.' in obj:
            split = obj.split('.')
            obj = split[0]
            attrlist = ['.'.join(split[1:])]
        else:
            attrlist = cmds.listAttr(obj, u=1, k=1) or []

        if force_ud:
            user_attrlist = cmds.listAttr(obj, ud=1, s=1) or []
            user_attrlist = [a for a in user_attrlist if a not in attrlist]
            attrlist.extend(user_attrlist)

        attrlist = [at for at in attrlist if cmds.objExists(obj + '.' + at)]
        attrlist = [at for at in attrlist if not cmds.getAttr(obj + '.' + at, type=True) in ['TdataCompound']]

        atval = OrderedDict()

        # Wildcard support for ignore
        ignore_list = []
        for item in ignore:
            ignore_list.extend(fnmatch.filter(attrlist, item))

        for attr in attrlist:
            if '.' in attr or attr in ignore_list:
                continue
            fullname = obj + '.' + attr
            value = get_user_value(fullname, kw=kw, kwpos=kwpos)
            if value != cmds.getAttr(fullname) and value is not None:
                atval[fullname] = value

        # Sort attributes so transformations are set after user attributes
        # This is meaningful for IK/FK switches
        attrlist = sort_attrlist(list(atval.keys()))

        for attr in attrlist:
            value = atval[attr]
            if cmds.getAttr(attr, se=1):
                try:
                    cmds.setAttr(attr, value)
                except:
                    pass

    if gpufix:
        bslist = cmds.ls(typ='blendShape')
        for bs in bslist:
            try:
                cmds.setAttr(bs + '.nds', 1)
                cmds.setAttr(bs + '.nds', 0)
            except:
                pass

    cmds.select(sel, ne=1, r=1)
    return 'Reset attributes complete.'


def add_user_value(objs=(), kw='reset_', kwpos='prefix', fromsel=True, remove=False, shapes=True):
    """
    Record a user value to changed attribute values
    User value attribute name format is usrVal_<attribute name>
    :param bool shapes: Consider also shapes
    :param objs: List of objects
    :param kw: User value keyword to look for
    :param kwpos: Keyword position, 'prefix' or 'suffix'
    :param fromsel: Get objects from current selection
    :param remove: Delete user value
    :return:
    """

    if kw == '' or kwpos == '':
        return 'Please specify keyword for user attributes.'

    sel = cmds.ls(sl=1)

    if fromsel:
        cmds.select(sel, r=1)
        objs = cmds.ls(sl=1)
        if shapes:
            shp = cmds.ls(cmds.listRelatives(objs, s=1, ni=1, f=1))
            if shp:
                objs += shp

    # tolerance used to consider if a value is different enough from default
    tol = .001
    attr_valid_types = ['bool', 'doubleLinear', 'doubleAngle', 'double', 'long', 'enum']

    prefix, suffix = '', ''
    if kwpos == 'prefix':
        prefix = kw
    elif kwpos == 'suffix':
        suffix = kw

    for obj in objs:
        attrlist = cmds.listAttr(obj, k=1, u=1, sn=1) or []
        for attr in attrlist:
            if '.' in attr or cmds.getAttr('{0}.{1}'.format(obj, attr), type=True) not in attr_valid_types:
                continue
            value = cmds.getAttr(obj + '.' + attr)
            default = get_default_value(obj + '.' + attr)
            # print (obj + '.' + attr), value, default
            userattr = '{}{}{}'.format(prefix, attr, suffix)
            different = abs(value - default) >= tol
            fullname = obj + '.' + userattr
            try:
                if cmds.objExists(fullname):
                    cmds.setAttr(fullname, l=0)
                    cmds.deleteAttr(obj, at=userattr)
                if different and not remove:
                    cmds.addAttr(obj, ln=userattr, at='double', dv=default)
                    cmds.setAttr(fullname, value, l=1)
            except:
                pass

    cmds.select(sel, ne=1, r=1)
    return 'User values changed.'


def get_default_value(attr):
    """
    Get the default value of an attribute (custom or not)
    For non custom, only basic transformations are taken in consideration
    :param attr: Full attribute name
    :return: Attribute default value
    """
    value = 0
    sn = cmds.ls(attr, sn=1)
    if sn:
        sn = sn[0].split('.')[-1]
        check = cmds.listAttr(attr, ud=1)
        if check:
            value = cmds.addAttr(attr, q=1, dv=1)
        if sn in ['sx', 'sy', 'sz', 'v']:
            value = 1
        if sn == 'ro':
            value = 0
    return value


def get_user_value(attr, kw='reset_', kwpos='prefix'):
    """
    Get the user value of an attribute (custom or not)
    if non existent returns the default value instead
    :param attr: Full attribute name
    :param kw: Keyword to look for
    :param kwpos: Keyword position, 'prefix' or 'suffix'
    :return: Value of recorded user attribute
    """
    value = get_default_value(attr)
    if kw is '':
        return value
    prefix, suffix = '', ''
    obj = attr.split('.')[0]
    sn = cmds.ls(attr, sn=1)
    if sn:
        sn = sn[0].split('.')[-1]
    if kwpos is 'prefix':
        prefix = kw
    elif kwpos is 'suffix':
        suffix = kw
    user = '{}.{}{}{}'.format(obj, prefix, sn, suffix)
    if cmds.objExists(user):
        value = cmds.getAttr(user)
    return value


def sort_attrlist(attrlist):
    """
    Sort given attribute list so user defined attributes are given first
    Attribute names must be full attribute names
    :param list attrlist:
    :return: Sorted list
    :rtype: list
    """
    user_attrlist = [a for a in attrlist if cmds.listAttr(a, ud=1)]
    other_attrlist = [a for a in attrlist if a not in user_attrlist]
    return user_attrlist + other_attrlist


def as_list(obj):
    """
    Conform input as a list if it isn't one (will conform tuple as list)
    :param any obj:
    :return: Input converted into a list
    :rtype: list
    """
    if type(obj) in (tuple, list):
        return list(obj)
    return [obj]
