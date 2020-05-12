"""Sanity_check module."""
import maya.cmds as mc
from smks_core.utils.pipe import lib, tools


class SanityCheck(object):
    def __init__(self, *args, **kwargs):
        super(SanityCheck, self).__init__(*args, **kwargs)
        self.results = []
        self._state = False

    def run(self, *methods):
        for method in methods:
            result = method()
            if result:
                self.results.append(result)
        if self.results:
            self._state = False
        else:
            self._state = True

        return (self.state, self.results)

    @property
    def state(self):
        return self._state

    # @property
    # def message(self):
    #     if self.results:
    #         return '\n'.join(self.results)
    #     else:
    #         return []


class CheckMod(SanityCheck):
    def __init__(self, bksn_name, *args, **kwargs):
        super(CheckMod, self).__init__(*args, **kwargs)
        self.msh_grp = str(lib.MSH_GRP)
        self.vray_attr = str(lib.VRAY_ATTR)
        self.run(
            self.check_bksn,
            self.check_msh_grp,
            self.check_vray_user_attr,
        )

    def check_bksn(self):
        bksn_name = tools.get_bksn_name()
        found_bksn = mc.ls(bksn_name, typ='objectSet')
        if not found_bksn:
            return 'No BKSN could be found.'
        if not mc.sets(bksn_name, m=True):
            return 'BKSN is empty.'

    def check_msh_grp(self):
        if not mc.ls(self.msh_grp):
            return "No '{}' found.".format(self.msh_grp)

        if not mc.ls(self.msh_grp, typ='transform'):
            return "'{}' should be of type 'transform'".format(self.msh_grp)

    def check_vray_user_attr(self):
        if not mc.ls('.'.join([self.msh_grp, self.vray_attr])):
            return "No '{}' on '{}'.".format(self.vray_attr, self.msh_grp)


class CheckForAnim(SanityCheck):
    def __init__(self, *args, **kwargs):
        super(CheckForAnim, self).__init__(*args, **kwargs)
        self.run()


class CheckAnim(SanityCheck):
    def __init__(self, *args, **kwargs):
        super(CheckAnim, self).__init__(*args, **kwargs)
        self.run()
