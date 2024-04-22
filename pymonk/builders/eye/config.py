from smks_core.pymonk.builders.eye.core_eye_builder import CoreEyeBuilder
from smks_core.pymonk.builders.eye.cornea_builder import CorneaBuilder
from smks_core.pymonk.builders.eye.eyeball_builder import EyeballBuilder
from smks_core.pymonk.builders.eye.iris_builder import IrisBuilder
from smks_core.pymonk.builders.eye.pupil_builder import PupilBuilder
from smks_core.pymonk.builders.eye.specular_builder import SpecularBuilder


EYE_SUB_BUILDERS = (CoreEyeBuilder,
                    CorneaBuilder,
                    EyeballBuilder,
                    IrisBuilder,
                    PupilBuilder,
                    SpecularBuilder)
