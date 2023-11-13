from abc import abstractmethod

from smks_core.rigging.pymonk.builders.abstract_builder import AbstractBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.model.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.limbs.settings.body_limbs import Eye


class AbstractEyeBuilder(AbstractBuilder):
    def __init__(self, model, limb_settings):
        assert isinstance(model, MayaLimbModel), (
            f'Expected a model of type MayaLimbModel, got: {model} of type: '
            f'{type(model)}.')
        assert isinstance(limb_settings, Eye), (
            f'Expected limb_settings of type LimbSettings, got: '
            f'{limb_settings} of type: {type(limb_settings)}.')
        super().__init__(model, limb_settings)

        # self.radius = self.pymel_limb.radius.get()
        self.definition = limb_settings.definition
        # Eye
        self.default_radius = limb_settings.default_radius
        # Eyeball
        self.default_eyeball_sections = limb_settings.default_eyeball_sections
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio
        # Iris
        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = \
            limb_settings.default_iris_radius_offset
        self.default_iris_inner_depth = limb_settings.default_iris_inner_depth
        self.default_iris_outer_depth = limb_settings.default_iris_outer_depth
        self.default_iris_width = limb_settings.default_iris_width
        self.default_iris_height = limb_settings.default_iris_height
        # Pupil
        self.default_pupil_radius = limb_settings.default_pupil_radius
        self.default_pupil_depth = limb_settings.default_pupil_depth
        self.default_pupil_width = limb_settings.default_pupil_width
        self.default_pupil_height = limb_settings.default_pupil_height
        # Specular
        self.default_specular_radius = limb_settings.default_specular_radius
        self.default_specular_depth_ratio = \
            limb_settings.default_specular_depth_ratio
        self.default_specular_voffset = limb_settings.default_specular_voffset
        self.default_specular_hoffset = limb_settings.default_specular_hoffset

        # Default Colors
        self.cornea_transparency = limb_settings.cornea_transparency

        # Shader Colors
        self.colors = limb_settings.colors

        self.center_item = model

        self.core = 'CoreBuilder'
        self.cornea = 'CorneaBuilder'
        self.eyeball = 'EyeballBuilder'
        self.iris = 'IrisBuilder'
        self.pupil = 'PupilBuilder'
        self.specular = 'SpecularBuilder'

        self.parts = (self.core,
                      self.cornea,
                      self.eyeball,
                      self.iris,
                      self.pupil,
                      self.specular,
                      # self.eyelid,
                      )

        self.build_filter = {
            self.core: True,
            self.cornea: True,
            self.eyeball: True,
            self.iris: True,
            self.pupil: True,
            self.specular: True,
            # self.eyelid: True,
        }

    revolve_build_crv_grp = item_limb_property(Ae.REVOLVE_BUILD_CRV_GRP, None)
    revolved_surf_grp = item_limb_property(Ae.REVOLVE_SURF_GRP, None)
    loft_build_crv_grp = item_limb_property(Ae.LOFT_BUILD_CRV_GRP, None)
    system_grp = item_limb_property(Ae.SYSTEM_GRP, None)
    system_msh_grp = item_limb_property(Ae.SYSTEM_MSH_GRP, None)
    anim_offset_grp = item_limb_property(Ae.ANIM_OFFSET_GRP, None)
    msh_grp = item_limb_property(Ae.MSH_GRP, None)
    eye_placement_null = item_limb_property(Ae.EYE_PLACEMENT_NULL, None)
    aim_anim = item_limb_property(Ae.AIM_ANIM, None)
    anim_grp = item_limb_property(Ae.ANIM_GRP, None)
    skin_grp = item_limb_property(Ae.SKIN_GRP, None)
    build_grp = item_limb_property(Ae.BUILD_GRP, None)
    build_crv_grp = item_limb_property(Ae.BUILD_CRV_GRP, None)
    build_surf_grp = item_limb_property(Ae.BUILD_SURF_GRP, None)
    lofted_surf_grp = item_limb_property(Ae.LOFTED_SURF_GRP, None)
    uv_msh_grp = item_limb_property(Ae.UV_MSH_GRP, None)
    eye_skin = item_limb_property(Ae.EYE_SKIN, None)

    # rigging nodes
    ffd = item_limb_property(Ae.FFD, None)

    @property
    def name(self):
        return self.__class__.__name__.lower()

    @property
    def buildable_part_names(self):
        return [part for part in self.parts if self.build_filter.get(part)]

    @property
    def buildable_parts(self):
        """
        buildable parts

        :return: every part than can be built including core
        :rtype: list
        """
        names = self.buildable_part_names
        from smks_core.rigging.pymonk.builders import BUILDERS_MANAGER
        builder_part_classes = BUILDERS_MANAGER.get_builders(names)
        args = (self, self.model, self.limb_settings)
        return [builder(*args) for builder in builder_part_classes]

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @abstractmethod
    def build(self):
        pass
