import sys

SMKS_CORE_PATH = r'/'
MAYA_TOOLS_PATH = r'/'
for path in (SMKS_CORE_PATH, MAYA_TOOLS_PATH):
    if path not in sys.path:
        sys.path.append(path)
