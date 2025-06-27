import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test


def add_selected_to_gpu_controller_set():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run("OK")
