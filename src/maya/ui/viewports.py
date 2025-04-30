from pymel import core as pm


def view_fit(items):
    pm.select(items, replace=True)
    pm.viewFit()
    pm.select(clear=True)
