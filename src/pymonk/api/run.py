from supa.resources import icons


def run_pymonk_anim():
    from smks_core.src.pymonk.controllers._logging_manager import (
        _PymonkLoggingManager)
    from smks_core.src.pymonk.controllers.view_controllers.\
        pymonk_anim_view_controller import PymonkAnimViewController
    from smks_core.src.pymonk.models.pymonk_editable_model import (
        PymonkEditableModel)
    from smks_core.src.pymonk.views.anim_maya_widget import (
        AnimMayaWidget)
    model = PymonkEditableModel()
    view = AnimMayaWidget()
    logging = _PymonkLoggingManager()
    controller = PymonkAnimViewController(model, view, logging.logger)
    view.show()
    return controller


def run_actorize():
    from smks_core.src.pymonk.controllers._logging_manager import (
        _PymonkLoggingManager)
    from smks_core.src.pymonk.models.pymonk_editable_model import (
        PymonkEditableModel)
    from smks_core.src.pymonk.views.actorize_maya_widget import (
        ActorizeMayaWidget)
    from smks_core.src.pymonk.controllers.view_controllers.\
        pymonk_actorize_view_controller import PymonkActorizeViewController
    model = PymonkEditableModel()
    view = ActorizeMayaWidget()
    logger = _PymonkLoggingManager().logger
    controller = PymonkActorizeViewController(model, view, logger)
    controller.initialize()


def run_pymonk():
    from smks_core.src.pymonk.controllers.pymonk_main_controller import (
        PymonkMainController)
    from smks_core.src.pymonk.models.pymonk_editable_model import (
        PymonkEditableModel)
    from smks_core.src.pymonk.views.rigging_maya_widget import (
        RiggingMayaWidget)

    controller = PymonkMainController(model=PymonkEditableModel(),
                                      view=RiggingMayaWidget())
    controller.initialize()
