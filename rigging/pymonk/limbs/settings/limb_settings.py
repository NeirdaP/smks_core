from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    MissingPymelLimbAttributeError
from smks_core.rigging.pymonk.limbs.settings._abstract_limb_settings import \
    _AbstractLimbSettings
from smks_core.rigging.pymonk.builders.limb_initializers.limb_initializer import LimbInitializer
from smks_core.rigging.pymonk.builders.guide_builders.guide_builder \
    import GuideBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_parent_switch_rig_builder import \
    FkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder \
    import PreRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder \
    import RibbonRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum


class LimbSettings(_AbstractLimbSettings):
    """
    Provide default settings for every limb type.
    """

    def __init__(self):
        super().__init__()
        self._conditional_guide_builders = ((None, GuideBuilder), )
        self._conditional_mod_builders = ()
        self._conditional_rig_builders = (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, IkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.FK_PARENT_SWITCH, FkParentSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (AttributesEnum.ADD_RIBBON, RibbonRigBuilder),
            (None, PostRigBuilder),
        )

    def _get_conditional_builders(self, input_list, limb_model) -> tuple:
        """
        Return a tuple of every initialized builder instances depending on
        given input_dict composed of conditions (dict key) each associated
        with a builder class (dict value).
        :param input_list:
        :param limb_model:
        :return:
        """
        rig_builders = []
        for attr_name, builder_type in input_list:
            try:
                if (attr_name is None or
                        limb_model.get_attribute(attr_name).get()):
                    rig_builders.append(builder_type(limb_model, self))
            except MissingPymelLimbAttributeError:
                continue
        return tuple(rig_builders)

    def initialize(self, pymel_limb):
        LimbInitializer(pymel_limb, self)

    def get_guide_builders(self, limb_model) -> tuple:
        return self._get_conditional_builders(self._conditional_guide_builders,
                                              limb_model)

    def get_mod_builders(self, limb_model) -> tuple:
        """
        Return a tuple of necessary ModBuilders (ModBuilders should be run
        prior to Rig Builders)
        :param limb_model:
        :type limb_model: MayaLimbModel
        :return: list of mod builders
        :rtype: tuple
        """
        return self._get_conditional_builders(self._conditional_mod_builders,
                                              limb_model)

    def get_rig_builders(self, limb_model) -> tuple:
        """
        Return a tuple of necessary RigBuilders
        :param limb_model: limb model instance
        :type limb_model: MayaLimbModel
        :return: list of rig builder(s)
        :rtype: tuple
        """
        return self._get_conditional_builders(self._conditional_rig_builders,
                                              limb_model)
