
def add_selected_to_gpu_controller_set():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    _SESSION.kabaret_context.add_to_gpu_controllers.run("OK")
