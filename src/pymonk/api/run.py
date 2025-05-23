
def run_pymonk():
    from supa.resources import icons
    print(icons)

    from smks_core.src.pymonk.controllers.pymonk_main_controller import (
        PymonkMainController)
    from smks_core.src.pymonk.models.pymonk_editable_model import (
        PymonkEditableModel)
    from smks_core.src.pymonk.views.main_rigging_widget import (
        MainRiggingWidget)

    controller = PymonkMainController(model=PymonkEditableModel(),
                                      view=MainRiggingWidget())
    controller.initialize()


def run_actorize():
    from smks_core.src.pymonk.controllers._logging_manager import \
        _PymonkLoggingManager
    from smks_core.src.pymonk.models.pymonk_editable_model import \
        PymonkEditableModel
    from smks_core.src.pymonk.views.actorize_window import (
        ActorizeWindow)
    from smks_core.src.pymonk.controllers.view_controllers.pymonk_view_controller import PymonkViewController
    model = PymonkEditableModel()
    view = ActorizeWindow()
    logger = _PymonkLoggingManager().logger
    controller = PymonkViewController(model, view, logger)
    controller.initialize()
