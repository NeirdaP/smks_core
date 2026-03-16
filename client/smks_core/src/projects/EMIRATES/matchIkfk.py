# coding:utf-8
"""
    :module: matchIkFk.py
    :description: Match IK/FK/Pin/Soft IK functions
    Designed to be independent from the rig itself as much as possible, the IkFk adding function is included
    :author: Michel 'Mitch' Pecqueur
    :date: 2017.02

# Match IK/FK (toggle)
import matchIkfk as ikfk
ikfk.match_ikfk(inview_message=1)

# Pin IK (no toggle)
import matchIkfk as ikfk
ikfk.match_ikfk(do_pin=1,inview_message=1)
"""

import math
from collections import OrderedDict
import inspect

from maya import cmds

import maya.OpenMaya as om

from .resetAttr import reset_attr


def match_ikfk(ctrl=None, do_pin=False, do_key=True, pre_key=False, do_soft=True, fromsel=True, kw='ZS_set',
               inview_message=False, debug=False):
    """
    Perform a fk/ik matching in a toggle fashion
    :param list ctrl: List of controls to process
    :param bool do_pin: Do a ik pin switch instead of fk/ik toggle
    :param bool do_key: Set keyframes if True, otherwise only matching is applied
    :param bool pre_key: Also set key on previous frame
    :param bool do_soft: Attempt to perform matching by keeping softIk attribute value if applicable,
    An iterative process is then evaluated to solve the matching.
    :param bool inview_message: Display in-view message
    :param bool debug: Print match dictionary and other information
    :param bool fromsel: Apply match on current selection instead
    :param str kw: Keyword to look for defining a zone set.
    The control featuring fk/ik switch MUST be a member of a set containing this keyword for the switch to work.
    :return:
    """

    ct = cmds.currentTime(q=1)

    if fromsel:
        ctrl = cmds.ls(sl=1)
        if not ctrl:
            return

    ctrl = cmds.listConnections(ctrl, s=0, d=1, t='objectSet') or []
    ctrl = list(set([a for a in ctrl if kw in a]))
    ctrl = [cmds.listConnections(item + '.switchIKFK', s=1, d=0, t='transform') for item in ctrl if
            cmds.objExists(item + '.switchIKFK')]
    ctrl = [item[0] for item in ctrl if item]
    if not ctrl:
        return

    # Temporary disable of autokey
    if do_key:
        autokey = cmds.autoKeyframe(q=1, st=1)
        cmds.autoKeyframe(st=False)
    fkiksw_val = []
    for item in ctrl:
        kwargs = mattr_to_dict(item, nicename=True, ct='match_attr')
        kwargs.update(mattrmess_to_dict(item, nicename=True, ct='match_mess'))
        ikspecs = fargspecs_to_dict(match_ik)
        fkspecs = fargspecs_to_dict(match_fk)

        fkiksw = cmds.getAttr(kwargs['fkiksw'])
        fkiksw_en = kwargs['fkiksw_en']
        fkiksw = abs(fkiksw - fkiksw_en[0]) > abs(fkiksw - fkiksw_en[1])
        fkiksw_val.append(fkiksw)
        msms_at = ['iktgt', 'ikctrl', 'pvctrl', 'pinctrl']
        atms_at = ['fkiksw', 'pinsw', 'twist', 'stsw', 'softsw', 'footlift']
        fltr = msms_at + atms_at

        if do_key:
            keys = ['ikctrl', 'pvctrl', 'pinctrl', 'fkmdest', 'fkreset', 'ikmdest', 'ikreset']
            keyable = [item]
            if not kwargs['fkjoints']:
                keyable += kwargs['joints']
            for key in keys:
                values = kwargs[key]
                if values:
                    keyable += values
            keyable = list(set(keyable))
            if pre_key:
                cmds.setKeyframe(keyable, t=ct - 1.0)
            # Mute keys before matching to avoid evaluation weirdness
            cmds.mute(keyable)

        kwargs.update({key: as_item(value) for (key, value) in zip(list(kwargs.keys()), list(kwargs.values())) if key in fltr})

        if debug:
            print('Args: ', kwargs)
            print('fkIk: ', fkiksw)

        if not fkiksw or do_pin:
            kwargs = filter_dict(kwargs, ikspecs)
            match_ik(do_pin=do_pin, do_soft=do_soft, do_switch=True, debug=debug, **kwargs)
        else:
            kwargs = filter_dict(kwargs, fkspecs)
            match_fk(do_switch=True, **kwargs)

        if do_key:
            cmds.setKeyframe(keyable)
            cmds.mute(keyable, disable=True, force=True)

    if do_key:
        cmds.autoKeyframe(st=autokey)
        cmds.dgdirty(ctrl, p=1)

    if inview_message:
        sw_message = ''
        for i, (item, ikfk_val) in enumerate(zip(ctrl, fkiksw_val)):
            if i:
                sw_message += '\n'
            if not ikfk_val:
                sw_message += item + '  >>  IK'
            else:
                sw_message += item + '  >>  FK'
        back_color = 0x00706610
        if 'R_' in item:
            back_color = 0x00993320
        elif 'L_' in item:
            back_color = 0x00203399
        cmds.inViewMessage(amg=sw_message, pos='topCenter', fade=True, bkc=back_color)


def match_fk(joints=('L_arm_01', 'L_arm_02', 'L_wrist'), fkjoints=None,
             fkiksw='L_arm_SW_ctrl.fkIk', fkiksw_en=(0, 1), do_switch=True,
             axis='y',
             fkmsrc=None, fkmdest=None, fkreset=None,
             fkscl=None, do_scl=True):
    """
    Match FK to IK
    :param list joints: Effective limb joints
    :param list fkjoints: FK joints, if None they're implicitly the same as 'joints'
    :param str fkiksw: fkik switch attribute full name
    :param list fkiksw_en: fkik switch values for - in respective order - FK and IK state
    :param bool do_switch: Set switch else just execute matching
    :param str axis: Stretch axis
    :param list fkmsrc: Match source for additional transforms (can be objects or attributes)
    :param list fkmdest: Match destination for additional transforms (can be objects or attributes)
    :param list fkreset: Reset of additional transforms when switching to FK
    :param list fkscl: Attribute list to use when matching stretch, if None they're implicitly FK joints scale
    :param bool do_scl: Attempt to match stretch or not
    :return: Success as a boolean
    :rtype: bool
    """

    axis = axis.strip('-')
    ct = cmds.currentTime(q=1)

    if not fkjoints:
        fkjoints = joints
    pos = []
    length = []

    # Retrieve transformations from ikjoints
    for item in joints:
        pos.append(cmds.xform(item, q=1, a=1, ws=1, rp=1))
    rotdata = store_match(joints, fkjoints, chn=[0, 1])
    # Calculate length of each bone
    for i, item in enumerate(joints[:-1]):
        length.append((Vector(*pos[i + 1]) - Vector(*pos[i])).norm())

    # Store Xtra control matching data
    if fkmsrc:
        data = store_match(fkmsrc, fkmdest, chn=[1, 1])

    # Switch to FK
    if do_switch:
        cmds.setAttr(fkiksw, fkiksw_en[0])

    # Reset given objects (for example : reverse foot controls)
    if fkreset:
        reset_attr(objs=fkreset, fromsel=False)

    # Apply transformations on target
    restore_match(rotdata)

    # Restore Xtra control matching data
    if fkmsrc:
        restore_match(data)

    # Apply needed scale from current length
    if do_scl:
        if not fkscl:
            fkscl = [item + '.s' + axis for item in fkjoints[:-1]]
        scl = [cmds.getAttr(item) for item in fkscl]
        curpos = [cmds.xform(item, q=1, a=1, ws=1, rp=1) for item in joints]
        curlen = [(Vector(*curpos[i + 1]) - Vector(*curpos[i])).norm() for i in range(len(curpos) - 1)]
        scl = [scl[i] * length[i] / curlen[i] for i in range(len(curlen))]
        for i, item in enumerate(fkscl):
            cmds.setAttr(item, scl[i])
    return True


def match_ik(joints=('L_arm_01', 'L_arm_02', 'L_wrist'), ikjoints=None,
             fkiksw='L_arm_SW_ctrl.fkIk', fkiksw_en=(0, 1), do_switch=True,
             twist='L_arm_IK_ctrl.twist', tw_multofs=(1, 0),
             pinsw=None, pinsw_en=None,
             stsw=None, stsw_en=None,
             softsw=None, softsw_en=None,
             footlift=None, footlift_en=None,
             iktgt=None, ikctrl=None,
             pvctrl=None, pinctrl=None,
             axis='y',
             ikmsrc=None, ikmdest=None, ikreset=None,
             do_pin=False,
             ikscl=None, do_scl=True,
             do_soft=True, debug=False):
    """
    Match IK to FK
    :param list joints: Effective limb joints
    :param list ikjoints: IK joints, if None they're implicitly the same as 'joints'
    :param str fkiksw: fkik switch attribute full name
    :param list fkiksw_en: fkik switch values for - in respective order - FK and IK state
    :param bool do_switch: Set switch else just execute matching
    :param str axis: Stretch axis
    :param list ikmsrc: Match source for additional transforms (can be objects or attributes)
    :param list ikmdest: Match destination for additional transforms (can be objects or attributes)
    :param list ikreset: Reset of additional transforms when switching to IK
    :param list ikscl: Scale attributes to use when matching stretch, if None they're implicitly IK joints scale
    :param bool do_scl: Attempt to match stretch or not
    :param twist: IK twist attribute full name
    :param tw_multofs: IK twist attribute multiplier and offset values in respective order
    :param str pinsw: Pin switch attribute full name
    :param list pinsw_en: Pin switch values for - in respective order - disabled and enabled state
    :param str iktgt: Match target for IK control
    :param str ikctrl: IK control
    :param str pvctrl: Pole vector control
    :param str pinctrl: Pin control
    :param bool do_pin: Match pin control on limb middle joint
    :param str stsw: Stretch switch attribute full name
    :param list stsw_en: Stretch switch values for - in respective order - disabled and enabled state
    :param str softsw: Soft IK switch attribute full name
    :param list softsw_en: Soft IK switch values for - in respective order - disabled and enabled state
    :param str footlift: AutoFootLift switch attribute full name
    :param list footlift_en: AutoFootLift switch values for - in respective order - disabled and enabled state
    :param bool do_soft: Attempt to perform matching by keeping soft attribute value if applicable,
    An iterative process is used to solve the matching.
    :param bool debug: Print some information about matching (most notably iterative matching)
    :return: Success as a boolean
    :rtype: bool
    """

    axis = axis.strip('-')

    if softsw and do_soft:
        do_soft = (False, True)[cmds.getAttr(softsw) > softsw_en[0]]
    else:
        do_soft = False

    if stsw:
        stretch = (False, True)[cmds.getAttr(stsw) > stsw_en[0]]
    else:
        stretch = False

    if not ikjoints:
        ikjoints = joints
    pos = []
    length = []

    # Retrieve transformations from source
    for item in joints:
        pos.append(cmds.xform(item, q=1, a=1, ws=1, rp=1))
    # Calculate length of each bone
    for i, item in enumerate(joints[:-1]):
        length.append((Vector(*pos[i + 1]) - Vector(*pos[i])).norm())
    # Distance from IK root to IK ctrl
    distance = (Vector(*pos[0]) - Vector(*pos[-1])).norm()

    # Store Xtra control matching data
    if ikmsrc and ikmdest:
        data = store_match(ikmsrc, ikmdest, chn=[1, 1])

    # Get transformations on IK target
    ikdata = store_match([iktgt], [ikctrl], chn=[1, 1])

    # Switch to IK
    if do_switch:
        cmds.setAttr(fkiksw, fkiksw_en[1])

    # Reset given objects (for example : reverse foot controls)
    if softsw and not do_soft:  # To disable soft IK (iterative) match
        ikreset += [softsw]
    if ikreset:
        reset_attr(objs=ikreset, fromsel=False)

    # Match pin
    if pinctrl:
        cmds.xform(pinctrl, t=pos[1], ws=1)
    if pinsw:
        cmds.setAttr(pinsw, pinsw_en[int(do_pin)])

    # Apply transformations on IK ctrl
    restore_match(ikdata)

    # Calculate twist value from fk joints and pole vector positions
    pvpos = Vector(*cmds.xform(pvctrl, q=1, a=1, ws=1, rp=1))
    base = Vector(*pos[0])
    ikdir = Vector(*pos[-1]) - Vector(*pos[0])

    # Restore Xtra control matching data
    if ikmsrc:
        restore_match(data)

    # Twist Calculations
    va = (pvpos - base).cross(ikdir).unit()
    vb = (Vector(*pos[1]) - base).cross(ikdir).unit()
    sign = (-1, 1)[ikdir.dot(va.cross(vb)) > 0]
    # Clamping to avoid floating point precision loss resulting in cosinus out of domain
    dot = max(min(va.dot(vb), 1), -1)
    tw_val = math.degrees(math.acos(dot)) * sign

    # For soft non-stretch
    if do_soft:
        ikctrl_pos = cmds.xform(ikctrl, q=1, a=1, ws=1, rp=1)
        ikctrl_dir = Vector(*ikctrl_pos) - Vector(*pos[0])

    # Apply twist
    cmds.setAttr(twist, tw_val * tw_multofs[0] + tw_multofs[1])

    # Get scale attributes and values
    if not ikscl:
        ikscl = [item + '.s' + axis for item in ikjoints[:-1]]
    scl = [cmds.getAttr(item) for item in ikscl]

    # Apply needed scale from current length
    # TODO : scale should neither be iterated nor compensated in stretch mode when limb is fully elongated
    # It should probably just be "normalized".
    # Find a simple and most of all reliable way to detect when limb is elongated.
    # Probably when 'limb length' almost equals 'ikroot to ikctrl distance'
    # # Normalize scale
    # nrm = float(len(scl)) / sum(scl)
    # scl = [a * nrm for a in scl]
    # for i, item in enumerate(ikscl):
    #     cmds.setAttr(item, scl[i])

    if do_scl:
        curpos = [cmds.xform(item, q=1, a=1, ws=1, rp=1) for item in joints]
        curlen = [(Vector(*curpos[i + 1]) - Vector(*curpos[i])).norm() for i in range(len(curpos) - 1)]
        scl = [(length[i] / curlen[i]) * scl[i] for i in range(len(curlen))]
        for i, item in enumerate(ikscl):
            cmds.setAttr(item, scl[i])

    if do_soft:
        if not stretch:
            # Soft non-stretch
            call = lambda x: soft_func(x, distance=distance, rootpos=pos[0], endjoint=joints[-1], ikdir=ikctrl_dir(),
                                       ikctrl=ikctrl)
            value = lerp_find(a=.5, b=1.5, tol=.000001, maxit=32, func=call, debug=debug)
            ikctrl_pos = Vector(*pos[0]) + ikctrl_dir * value
            cmds.xform(ikctrl, a=1, ws=1, t=ikctrl_pos())
            if footlift:
                cmds.setAttr(footlift, footlift_en[0])  # Foot lift MUST be disabled in this case
        else:
            # Soft stretch
            call = lambda x: soft_stretch_func(x, length=sum(length), joints=joints, scl=scl, scale_attr=ikscl)
            value = lerp_find(a=.1, b=1.9, tol=.000001, maxit=32, func=call, debug=debug)
            for i, item in enumerate(ikjoints[:-1]):
                cmds.setAttr(ikscl[i], scl[i] * value)

    return True


def add_match(obj, kw, viz,
              joints, fkjoints, ikjoints,
              fkscl, ikscl,
              fkmsrc, fkmdest, fkreset,
              ikmsrc, ikmdest, ikreset,
              iktgt, ikctrl, pvctrl, pinctrl,
              fkiksw, pinsw, twist,
              fkiksw_en, pinsw_en, tw_multofs, axis,
              stsw, softsw, footlift,
              stsw_en, softsw_en, footlift_en,
              ):
    """
    Add attributes and connections on a given control to allow fkik matching
    :param str obj: Given controls
    :param str kw: Keyword used for zone set
    :param bool viz: Make attributes visible or hidden
    :param list joints:
    :param list fkjoints:
    :param list ikjoints:
    :param list fkscl:
    :param list ikscl:
    :param list fkmsrc:
    :param list fkmdest:
    :param list fkreset:
    :param list ikmsrc:
    :param list ikmdest:
    :param list ikreset:
    :param str iktgt:
    :param str ikctrl:
    :param str pvctrl:
    :param str pinctrl:
    :param str fkiksw:
    :param str pinsw:
    :param str twist:
    :param list fkiksw_en:
    :param list pinsw_en:
    :param list tw_multofs:
    :param str axis:
    :return:
    """

    m_msms_at = ['joints', 'fkjoints', 'ikjoints']
    m_msms_at += ['fkscl', 'ikscl']
    m_msms_at += ['fkmsrc', 'fkmdest', 'fkreset']
    m_msms_at += ['ikmsrc', 'ikmdest', 'ikreset']
    msms_at = ['iktgt', 'ikctrl', 'pvctrl', 'pinctrl']
    atms_at = ['fkiksw', 'pinsw', 'twist', 'stsw', 'softsw', 'footlift']
    list_at = ['fkiksw_en', 'pinsw_en', 'tw_multofs', 'axis', 'stsw_en', 'softsw_en', 'footlift_en']

    if not viz:
        viz = False

    for item in m_msms_at:
        atname = item + 'IKFK'
        cmds.addAttr(obj, ln=atname, nn=item, ct='match_mess', at='message', m=True, h=not viz)
        cmds.setAttr('{}.{}'.format(obj, atname), k=viz)
        val = eval(item)
        if val:
            for i, msitem in enumerate(val):
                if '.' in msitem:
                    cmds.connectAttr(msitem, '{}.{}[{}]'.format(obj, atname, i), f=True)
                else:
                    cmds.connectAttr(msitem + '.message', '{}.{}[{}]'.format(obj, atname, i), f=True)

    for item in msms_at:
        atname = item + 'IKFK'
        cmds.addAttr(obj, ln=atname, nn=item, ct='match_mess', at='message', h=not viz)
        cmds.setAttr('{}.{}'.format(obj, atname), k=viz)
        val = eval(item)
        if val:
            cmds.connectAttr(val + '.message', '{}.{}'.format(obj, atname), f=True)

    for item in atms_at:
        atname = item + 'IKFK'
        cmds.addAttr(obj, ln=atname, nn=item, ct='match_mess', at='message', h=not viz)
        cmds.setAttr('{}.{}'.format(obj, atname), k=viz)
        val = eval(item)
        if val:
            cmds.connectAttr(val, '{}.{}'.format(obj, atname), f=True)

    for item in list_at:
        atname = item + 'IKFK'
        cmds.addAttr(obj, ln=atname, nn=item, ct='match_attr', dt='string', h=not viz)
        val = eval(item)
        if val:
            cmds.setAttr('{}.{}'.format(obj, atname), str(val), type='string', k=viz)

    if not kw:
        kw = 'ZS_set'
    ctrlset = cmds.listConnections(obj, s=0, d=1, t='objectSet') or []
    ctrlset = [a for a in ctrlset if kw in a]
    if not ctrlset:
        ctrlset = cmds.sets(obj, n=obj + '_' + kw)
    else:
        ctrlset = ctrlset[0]
    atname = 'switchIKFK'
    cmds.addAttr(ctrlset, ln=atname, at='message', h=not viz)
    cmds.connectAttr(obj + '.message', '{}.{}'.format(ctrlset, atname), f=True)


# ---- Auxiliary functions ----

def store_match(src, dest, chn=(1, 1)):
    """
    Get transformations (translation, rotation) or attribute values from given objects as a dictionary
    :param list src: Source objects or attributes
    :param list dest: Destination objects or attributes
    :param list chn: Enabled matching channels (translation, rotation)
    :return: Pose data dictionary
    :rtype: OrderedDict
    """
    if not dest:
        dest = src
    result = OrderedDict()
    for a, b in zip(src, dest):
        if '.' in a:
            val = cmds.getAttr(a)
            result[b] = val
        else:
            pos = None
            rot = None
            if chn[0]:
                pos = cmds.xform(a, q=1, a=1, ws=1, rp=1)
            if chn[1]:
                rot = get_rot(a + '.wm', cmds.getAttr(b + '.ro'))
            result[b] = [pos, rot]
    return result


def restore_match(data):
    """
    Restore previously stored matching data
    :param dict data: Pose data dictionary
    :return:
    """

    # To key in local space but does not work well, refresh problems
    do_key = False
    axis = ['x', 'y', 'z']

    for item in list(data.keys()):
        if '.' in item:
            if cmds.getAttr(item, se=1):
                if do_key:
                    cmds.setKeyframe(item, v=data[item])
                else:
                    cmds.setAttr(item, data[item])
        else:
            xform = data[item]
            local = get_local_xform(item, pos=xform[0], rot=xform[1])
            if xform[0] and cmds.getAttr(item + '.t', se=1):
                if do_key:
                    for i, val in enumerate(xform[0]):
                        cmds.setKeyframe('{}.t{}'.format(item, axis[i]), v=local[0][i])
                else:
                    cmds.xform(item, t=xform[0], ws=1, a=1)
            if xform[1] and cmds.getAttr(item + '.r', se=1):
                if do_key:
                    for i, val in enumerate(xform[1]):
                        cmds.setKeyframe('{}.r{}'.format(item, axis[i]), v=local[1][i])
                else:
                    cmds.xform(item, ro=xform[1], ws=1, a=1)


def get_rot(matrix, ro=0):
    """
    Get rotation from a transformation matrix using a given rotation order
    :param str matrix: Matrix attribute
    :param int ro: Desired rotate order index
    :return: Rotation with given rotate order
    :rtype: list
    """
    mm = om.MMatrix()
    om.MScriptUtil.createMatrixFromList(cmds.getAttr(matrix), mm)
    tm = om.MTransformationMatrix(mm)
    rot = tm.eulerRotation()
    rot.reorderIt(ro)
    return [math.degrees(a) for a in (rot.x, rot.y, rot.z)]


def filter_dict(src, fltr):
    """
    Filter a source dictionary with the keys of a second one
    Keys not in filtering dictionary will be discarded
    :param dict src: Dictionary to process
    :param dict fltr: Filtering dictionary
    :return: Filtered dictionary
    :rtype: dict
    """
    return {key: value for (key, value) in zip(list(src.keys()), list(src.values())) if key in fltr}


def as_item(obj):
    """
    Conform input as a simple item if input is a list
    :param any obj:
    :return: Input converted into a simple item
    :rtype: any
    """
    if type(obj) in (tuple, list) and obj:
        return obj[0]
    return obj


def get_local_xform(obj, pos=None, rot=None):
    """
    Calculate local transformations values for a given transform from given world position and rotation values
    :param str obj: The transformations will be calculated for this object
    :param list pos: World position values
    :param list rot: World rotation values (the rotate order is assumed to be the same as object)
    :return: Transformations values in local space
    :rtype: list, list
    """

    ro = cmds.getAttr(obj + '.ro')
    jo_at = obj + '.jo'

    jo = None
    if cmds.objExists(jo_at):
        jo = cmds.getAttr(obj + '.jo')[0]

    rolist = [om.MTransformationMatrix.kXYZ,
              om.MTransformationMatrix.kYZX,
              om.MTransformationMatrix.kZXY,
              om.MTransformationMatrix.kXZY,
              om.MTransformationMatrix.kYXZ,
              om.MTransformationMatrix.kZYX]

    posr = ([0, 0, 0], pos)[bool(pos)]
    rotr = ([0, 0, 0], rot)[bool(rot)]
    jor = ([0, 0, 0], jo)[bool(jo)]

    # Parent inverse matrix
    pim = om.MMatrix()
    om.MScriptUtil.createMatrixFromList(cmds.getAttr(obj + '.pim'), pim)

    # Transform matrix
    tm = om.MTransformationMatrix()
    tm.setTranslation(om.MVector(*posr), om.MSpace.kWorld)
    util = om.MScriptUtil()
    util.createFromDouble(*[math.radians(a) for a in rotr])
    ptr = util.asDoublePtr()
    tm.setRotation(ptr, rolist[ro])

    # Joint orient matrix
    jom = om.MTransformationMatrix()
    util = om.MScriptUtil()
    util.createFromDouble(*[math.radians(a) for a in jor])
    ptr = util.asDoublePtr()
    jom.setRotation(ptr, rolist[ro])

    pom = tm.asMatrix() * pim
    rom = tm.asMatrix() * pim * jom.asMatrixInverse()

    if pos:
        pos = om.MTransformationMatrix(pom).getTranslation(om.MSpace.kTransform)
        pos = [pos[0], pos[1], pos[2]]
    if rot:
        rot = om.MTransformationMatrix(rom).eulerRotation()
        rot.reorderIt(cmds.getAttr(obj + '.ro'))
        rot = [math.degrees(a) for a in (rot.x, rot.y, rot.z)]

    return pos, rot


# ---- Iteration functions for soft IK matching ----

def test_f1(x):
    # Test function for iterator, iterator has to find a value close to 2 as solution
    return x ** 3 - 8


def soft_stretch_func(value, length, joints, scl, scale_attr):
    """
    Function to feed in iterator to solve match IK in soft stretch mode
    :param float value: Input scale value which acts as function parameter
    :param float length: Targeted limb length
    :param list joints: Resulting joints
    :param list scale_attr: Joint scaling attributes (IK chain)
    :param list scl: Scale values
    :return: Resulting length minus targeted length (which has to converge to zero)
    :rtype: float
    """
    # Apply values to rig controls as input parameter
    if value != 1.0:
        for i, item in enumerate(scale_attr):
            cmds.setAttr(item, value * scl[i])
    # Get result on rig
    pos = [cmds.xform(item, q=1, a=1, ws=1, rp=1) for item in joints]
    curlen = [(Vector(*pos[i + 1]) - Vector(*pos[i])).norm() for i in range(len(pos) - 1)]
    result = sum(curlen)
    # As this is not a genuine function since we tweak rig controls, we restore original values afterwards
    if value != 1.0:
        for i, item in enumerate(scale_attr):
            cmds.setAttr(item, scl[i])
    # Difference with desired result (which has to converge to 0)
    result -= length
    return result


def soft_func(value, distance, rootpos, ikdir, endjoint, ikctrl):
    """
    Function to feed in iterator to solve match IK in soft mode (non-stretch)
    :param float value: Input scale value which acts as function parameter
    :param float distance: Targeted distance from IK start to IK end
    :param list rootpos: IK root position
    :param list ikdir: vector defined by IK ctrl and IK root
    :param str endjoint: Last joint of IK chain
    :param str ikctrl: IK control to move
    :return: Resulting distance minus targeted distance (which has to converge to zero)
    :rtype: float
    """
    # Apply values to rig controls as input parameter
    pa = Vector(*rootpos)
    if value != 1.0:
        pos = pa + Vector(*ikdir) * value
        cmds.xform(ikctrl, a=1, ws=1, t=pos())
    # Get result on rig
    pb = cmds.xform(endjoint, q=1, a=1, ws=1, rp=1)
    result = (Vector(*pb) - pa).norm()
    # As this is not a genuine function since we tweak rig controls, we restore original values afterwards
    if value != 1.0:
        pos = pa + Vector(*ikdir)
        cmds.xform(ikctrl, a=1, ws=1, t=pos())
    # Difference with desired result (which has to converge to 0)
    result -= distance
    return result


def bisection(a, b, tol=.00001, maxit=32, func=test_f1, debug=True):
    """
    Basic root finding algorithm
    Search the value when a given function equals 0 by repeatedly halving search interval
    Also known as dichotomy
    :param float a: Search range minimum
    :param float b: Search range maximum
    :param float tol: Tolerance
    :param int maxit: Maximum number of iterations
    :param function func: Python function to iterate, first argument has to be the iterated parameter
    :return: Searched value
    :rtype: float
    """
    i = 1
    guess = (a + b) * .5
    while i < maxit:
        guess = (a + b) * .5
        value = func(guess)
        if debug:
            print(guess, value)
        if abs(value) <= tol or (b - a) * .5 <= tol:
            if debug:
                print('Iterations: {} (success)'.format(i))
            return guess
        i += 1
        if value * func(a) > 0:
            a = guess
        else:
            b = guess
    if debug:
        print('Max iterations reached {} (fail)'.format(maxit))
    return guess


def lerp_find(a, b, tol=.00001, maxit=32, lerpit=5, func=test_f1, debug=True):
    """
    Improved root finding algorithm using a linear function to estimate searched parameter
    Yield faster convergence when refining
    :param float a: Search range minimum
    :param float b: Search range maximum
    :param float tol: Tolerance
    :param int maxit: Maximum number of iterations
    :param int lerpit: Start estimation from this iteration step - otherwise fall back to bisection
    :param function func: Python function to iterate, first argument has to be the iterated parameter
    :return: Searched value
    :rtype: float
    """
    i = 1
    estimate = None
    while i < maxit:
        if i >= lerpit:  # Estimate solution using affine function
            m = (value - f0) / (guess - x0)
            c = f0 - m * x0
            estimate = -c / m
            # Check if the estimate is within range
            if a < estimate < b:
                guess = estimate
            # Otherwise fall back to bisection
            else:
                if debug:
                    print('Linear estimate outside of range.')
                estimate = None
        if not estimate:
            if debug:
                print('Bisection.')
            guess = (a + b) * .5
        value = func(guess)
        if debug:
            print(guess, value)
        if abs(value) <= tol or (b - a) * .5 <= tol:
            if debug:
                print('Iterations: {} (success)'.format(i))
            return guess
        i += 1
        f0 = func(a)
        x0 = a
        if value * f0 > 0:
            a = guess
        else:
            b = guess
    if debug:
        print('Max iterations reached {} (fail)'.format(maxit))
    return guess


# ---- Math functions ----

class Vector(object):
    """
    N-dimensional Vector class
    """

    def __init__(self, *args):
        self.values = args

    def __str__(self):
        """
        Printable
        :rtype: str
        """
        return str(self.values)

    def __repr__(self):
        """
        Evaluable
        :rtype: str
        """
        return str(self.values)

    def __call__(self):
        """
        Get vector object as a list
        :return: List of float
        :rtype: list
        """
        return list(self.values)

    def __getitem__(self, idx):
        """
        Get the index value
        :rtype: float
        """
        return self.values[idx]

    def __iter__(self):
        """
        Iterable
        :return: List of float
        :rtype: list
        """
        return self.values.__iter__()

    def __len__(self):
        """
        Get the vector dimension
        :rtype: int
        """
        return len(self.values)

    def __neg__(self):
        """
        Negate vector
        :rtype: Vector
        """
        return self.__mul__(-1)

    def __add__(self, other):
        """
        +
        :rtype: Vector
        """
        result = tuple(a + b for a, b in zip(self.values, other.values))
        return Vector(*result)

    def __sub__(self, other):
        """
        -
        :rtype: Vector
        """
        result = tuple(a - b for a, b in zip(self.values, other.values))
        return Vector(*result)

    def __mul__(self, other):
        """
        *
        :rtype: Vector
        """
        if isinstance(self, type(other)):
            result = tuple(a * b for a, b in zip(self.values, other.values))
        elif isinstance(other, int) or isinstance(other, float):
            result = tuple(a * float(other) for a in self.values)
        return Vector(*result)

    def __rmul__(self, other):
        """
        Reverse multiplication
        :rtype: Vector
        """
        return self.__mul__(other)

    def __div__(self, other):
        """
        /
        :rtype: Vector
        """
        if isinstance(self, type(other)):
            result = tuple(a / b for a, b in zip(self.values, other.values))
        elif isinstance(other, int) or isinstance(other, float):
            result = tuple(a / float(other) for a in self.values)
        return Vector(*result)

    def __pow__(self, other):
        """
        **
        :rtype: Vector
        """
        result = tuple(a ** float(other) for a in self.values)
        return Vector(*result)

    def norm(self):
        """
        Magnitude of vector
        :rtype: float
        """
        return math.sqrt(sum(a ** 2 for a in self.values))

    def unit(self):
        """
        Normalize vector
        :rtype: Vector
        """
        norm = self.norm()
        if norm:
            normalized = tuple(a / norm for a in self.values)
            return Vector(*normalized)
        else:
            return self

    def dot(self, other):
        """
        Dot product
        :param Vector other:
        :rtype: float
        """
        return sum(a * b for a, b in zip(self.values, other.values))

    def matrix_mult(self, matrix):
        """
        Matrix is expected to be a list of list in row order
        Vector and matrix row dimensions are expected to match
        :rtype: Vector
        """
        result = tuple(self.dot(Vector(*row)) for row in matrix)
        return Vector(*result)

    def point_matrix_mult(self, matrix, point=1):
        """
        Vector is expected to be a 3d vector
        Matrix is expected to be a 4x4 matrix as a list of 16 floats (in column order : maya style)
        :rtype: Vector
        """
        pnt = Vector(*list(self) + [point])
        result = tuple(Vector(matrix[i], matrix[i + 4], matrix[i + 8], matrix[i + 12]).dot(pnt) for i in range(3))
        return Vector(*result)

    def cross(self, other):
        """
        Cross product of two 3d vectors
        :rtype: Vector
        """
        u, v = self, other
        return Vector(*[u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])

    def __xor__(self, other):
        """
        **
        :rtype: Vector
        """
        return self.cross(other)

    def lerp(self, other, x):
        """
        Linear interpolation between two vectors
        :param other:
        :param float x: Blending factor
        :return: Vector
        """
        u, v = self, other
        result = tuple(lerp(a, b, x) for a, b in zip(u, v))
        return Vector(*result)


# ---- Dictionary functions ----

def mattr_to_dict(obj, ct='args*', nicename=True, fixlist=None, force_eval=False, ordered=False):
    """
    Return attributes with values of a given object as a dictionary
    Typical usage : Function kwargs.

    :param str obj: Given object
    :param str ct: Limit attribute retrieval to a given category
    :param bool nicename: Get nice names instead of long names
    :param list fixlist: String(s) to remove from attribute names to pass on resulting dictionary
    :param bool force_eval : always use eval to convert attributes (fails on string without quotes)
    Typically used for rigging unsupported by Maya like lists or NoneType and stored in strings
    :param bool ordered: Return an ordered dictionary instead of builtin dict type

    :return: Dictionary
    :rtype: dict or OrderedDict
    """
    attrlist = cmds.listAttr(obj, ct=ct)

    rv = (dict(), OrderedDict())[ordered]
    if not attrlist:
        return rv

    arglist = [at for at in attrlist if at == cmds.addAttr(obj + '.' + at, q=1, p=1)]

    argvalues = []
    for arg in arglist:
        value = cmds.getAttr(obj + '.' + arg, asString=True)
        if type(value) is list:
            value = value[0]
        elif type(value) is str:
            if force_eval:
                # Forced eval, typically fails on string without quotes
                value = eval(value)
            else:
                # Conditional eval, should work fine with any data type
                if value:
                    if value == 'None':
                        value = None
                    elif value[0] + value[-1] in ['[]', "''", '""', '{}', '()']:
                        value = eval(value)
        argvalues.append(value)

    if nicename:
        arglist = [cmds.addAttr(obj + '.' + at, q=1, nn=1) or at for at in attrlist]
    if fixlist:
        arglist = rm_fix(arglist, fixlist)

    rv.update(list(zip(arglist, argvalues)))
    return rv


def mattrmess_to_dict(obj, ct='message*', nicename=True, fixlist=None, suffix=['_GUIDE'], dummy_fix='_DUMMY',
                      rstrip='_', ordered=False, build_dict=None, ):
    """
    Return message attributes with plugs of a given object as a dictionary
    If retrieved plug is a set, the content is expanded
    Typical usage : Function kwargs.

    :param str obj: Given object
    :param str ct: Limit attribute retrieval to a given category
    :param bool nicename: Get nice names instead of long names
    :param list fixlist: String(s) to remove from attribute names to pass on resulting dictionary
    :param list suffix: Suffix to remove from retrieved attributes values as a last resort if not found in dictionary
    :param str dummy_fix: suffix used for dummy guides
    :param str rstrip: Trailing character to strip from retrieved connections
    :param bool ordered: Return an ordered dictionary instead of builtin dict type
    :param dict build_dict: dictionary used to convert guide name to rig name when using message connections

    :return dict: Dictionary
    :rtype: dict or OrderedDict
    """

    attrlist = cmds.listAttr(obj, ct=ct)

    build_dict = (dict(), build_dict)[bool(build_dict)]

    rv = (dict(), OrderedDict())[ordered]
    if not attrlist:
        return rv

    arglist = [at for at in attrlist if at == cmds.addAttr(obj + '.' + at, q=1, p=1)]

    argvalues = []
    for arg in arglist:
        plug = cmds.listConnections(obj + '.' + arg, s=1, d=0, p=1) or []
        if plug:
            plug = [a.replace('.message', '') for a in plug]
            tmp = []
            for pl in plug:
                if cmds.objectType(pl) == 'objectSet':
                    tmp += get_members(pl, fltr='transform')
                    # print pl, tmp
                    # tmp += cmds.sets(pl, q=1)
                else:
                    tmp.append(pl)
            # Remove potential doubles
            plug = list(OrderedDict.fromkeys(tmp))

        # Translate plug name to rig name using dict or by removing suffix
        for i, p in enumerate(plug):
            # If plug is a dummy, always do a simple replace
            if dummy_fix in p:
                plug[i] = plug[i].replace(dummy_fix, '')
                if rstrip:
                    plug[i] = plug[i].rstrip(rstrip)
            # Look into dictionary
            elif p in build_dict:
                plug[i] = build_dict[p]['result']
            # Not in dictionary
            else:
                plug[i] = rm_fix([plug[i]], suffix)[0]
                if rstrip:  # This is used to clean holder names (for example in leg or arm)
                    plug[i] = plug[i].rstrip(rstrip)
        argvalues.append(plug)

    if nicename:
        arglist = [cmds.addAttr(obj + '.' + at, q=1, nn=1) or at for at in attrlist]

    # Not sure if very useful anymore...
    if fixlist:
        arglist = rm_fix(arglist, fixlist)

    rv.update(list(zip(arglist, argvalues)))
    return rv


def fargspecs_to_dict(func):
    """
    Get function arguments specs as a dictionary

    :param object func: Python function

    :return: Dictionary with arguments as keys and default values as values
    :rtype: dict
    """
    specs = inspect.getargspec(func)
    if specs.defaults:
        if len(specs.defaults) < len(specs.args):
            result = dict(list(zip(specs.args, [None] + list(specs.defaults))))
        else:
            result = dict(list(zip(specs.args, specs.defaults)))
    else:
        result = dict(list(zip(specs.args, [None] * len(specs.args))))
    return result


def rm_fix(namelist, fixlist, mx=-1):
    """
    Remove suffixes (or prefixes) from names

    :param list namelist: List of names
    :param list fixlist: List of suffixes
    :param int mx: Max occurrences to replace

    :return: List of names
    :rtype: list
    """
    if namelist and fixlist:
        for i, name in enumerate(namelist):
            for fix in fixlist:
                name = '|'.join([item.replace(fix, '', mx) for item in name.split('|')])
            namelist[i] = name
    return namelist
