import logging
import pymel.core as pm
from smks_core.utils.maya import convert_geometries
from smks_core.rigging.eye import tools as eye_tools
from . import base


class Cornea(base.Base):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    eye_radius_attr = eye_tools.ctrl_property('eye_radius_attr')
    # ffd = eye_tools.ctrl_property('ffd')
    msh = eye_tools.ctrl_property('cornea_msh', '')

    @property
    def system_msh(self):
        return self.controller.cornea_system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self.controller.cornea_system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Cornea, self).__init__(controller)
        self.controller = controller

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_surf(self):
        self.surf, self.surf_node = pm.sphere(
            ax=self.secondary_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            n=self._get_name(self.name, 'nurbsSurface', self.side))
        pm.parent(self.surf, self.build_surf_grp)

    def _create_system_msh(self):
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.surf, name=self._get_name(
                '{}_system'.format(self.name), 'mesh', self.side))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _connect_control_attributes(self):
        pm.connectAttr(self.eye_radius_attr, self.surf_node.radius)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_surf()
        self._create_system_msh()

    def create_rig(self):
        logging.info('Creating rig {}'.format(self.__class__.__name__))
        self._bind_skin()

    def add_ffd(self):
        self._assign_ffd()
