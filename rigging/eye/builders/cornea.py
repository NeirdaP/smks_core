import logging
import pymel.core as pm
from smks_core.utils.maya import convert_geometries
from . import base
from smks_core.rigging.eye import tools as eye_tools


class Cornea(base.Base):

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Cornea, self).__init__(controller)
        self.controller = controller

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    # @property
    # def secondary_axis(self):
    #     return self.controller.secondary_axis

    # @property
    # def radius(self):
    #     return self.controller.radius

    # @property
    # def definition(self):
    #     return self.controller.definition

    # @property
    # def msh_grp(self):
    #     return self.controller.msh_grp

    # @property
    # def eye_radius_attr(self):
    #     return self.controller.eye_radius_attr

    # @property
    # def cornea_color(self):
    #     return self.controller.cornea_color

    # @property
    # def eye_loc(self):
    #     return self.controller.eye_loc

    # #       __   __
    # # |    /  \ /  `  /\  |
    # # |___ \__/ \__, /~~\ |___
    # @property
    # def cornea_surf(self):
    #     return self.controller.cornea_surf

    # @cornea_surf.setter
    # def cornea_surf(self, cornea_surf):
    #     self.controller.cornea_surf = cornea_surf

    # @property
    # def cornea_node(self):
    #     return self.controller.cornea_node

    # @cornea_node.setter
    # def cornea_node(self, cornea_node):
    #     self.controller.cornea_node = cornea_node

    # @property
    # def cornea_msh(self):
    #     return self.controller.cornea_msh

    # @cornea_msh.setter
    # def cornea_msh(self, cornea_msh):
    #     self.controller.cornea_msh = cornea_msh

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        # generate nurbs geometry
        self.cornea_surf, self.cornea_node = pm.sphere(
            ax=self.secondary_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            n=self._get_name('cornea', 'nurbsSurface', self.side))

        # generate poly geometry
        self.cornea_msh = convert_geometries.convert_nurbs_to_poly(
            self.cornea_surf, name=self._get_name('cornea', 'mesh', self.side))

        pm.parent(self.cornea_surf, self.build_surf_grp)
        pm.parent(self.cornea_msh, self.msh_grp)

        # connect attributes
        pm.connectAttr(self.eye_radius_attr, self.cornea_node.radius)

    def create_rig(self):
        self.create_msh()
