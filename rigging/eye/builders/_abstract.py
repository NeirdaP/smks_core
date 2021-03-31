import logging
from . import core
import pymel.core as pm
from smks_core.rigging import safe_duplicate


SPACE = ' ' * 4


class Builder(core.Core):
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Builder, self).__init__(controller)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_rig(self):
        logging.info('Creating rig {}'.format(self.name))
        self._bind_skin()

    def add_ffd(self):
        logging.info('Adding Ffd {}'.format(self.name))
        self._assign_ffd()

    def create_uv_msh(self):
        logging.info('Creating {} uv_msh ...'.format(self.name))
        self.uv_msh = safe_duplicate.safe_duplicate(self.system_msh)
        logging.info('{}Parenting uv_msh {} to uv_msh_grp {}'.format(
            SPACE, self.uv_msh, self.uv_msh_grp))
        pm.parent(self.uv_msh, self.uv_msh_grp)
