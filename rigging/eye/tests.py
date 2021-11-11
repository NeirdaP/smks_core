import pymel.core as pm


def model():
    from smks_core.rigging.naming_conventions import supamonks
    from smks_core.rigging.eye.builders.controllers import controller
    controller = controller.Controller()
    supamonks_instance = supamonks.Supamonks()

    test_model_loc =  pm.spaceLocator('test_model_eye_locator')
    core._create_eye_loc()
    core.store_model()