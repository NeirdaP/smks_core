import pymel.core as pm


def check_pymel_types():
    """
    Count occurences of eache type present in the scene and then try to
    instanciate one of each found type.
    """
    # SNIPPET: GET COUNT FOR ALL TYPES
    allColl = pm.ls('*')
    typeColl = list(set([x.type() for x in allColl]))
    # counter = 0

    typeCollCount = [[len(pm.ls(type=x)), x] for x in typeColl]
    typeCollCount.sort(key=lambda x: x[0])

    for typeCount, eachType in typeCollCount:
        if typeCount > 0:
            print('{:<5} {}'.format(typeCount, str(eachType)))

            # Try to instantiate one as a PyNode, and see if it causes a warning.
            pm.PyNode(pm.ls(type=eachType)[0])
