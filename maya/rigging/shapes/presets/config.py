import os


class ShapePreset:
    ARROW = 'Arrow'
    ARROW2 = 'Arrow2'
    ARROW4 = 'Arrow4'
    BROW = 'Brow'
    CIRCLE = 'Circle'
    CUBE = 'Cube'
    EYES = 'Eyes'
    FINGERS = 'Fingers'
    FLY = 'Fly'
    FOCUS = 'Focus'
    HALFMOON = 'HalfMoon'
    HEART = 'Heart'
    LOCATORTHICK = 'LocatorThick'
    OCTAGON = 'Octagon'
    PAN = 'Pan'
    PIN = 'Pin'
    PIN4 = 'Pin4'
    POOP = 'Poop'
    ROUNDARROW = 'RoundArrow'
    SENZUBEAN = 'SenzuBean'
    SHIFTEDSQUARE = 'ShiftedSquare'
    SHIFTEDCIRCLE = 'ShiftedCircle'
    SHIFTEDCUBE = 'ShiftedCube'
    SPHERE = 'Sphere'
    SQUARE = 'Square'
    TILT = 'Tilt'
    AXES = 'Axes'
    KINEMATICS = 'Kinematics'


ROTATION_DICT = {(0, 0, 1): (90, 0, 0),
                 (1, 0, 0): (0, 0, -90),
                 (0, 0, -1): (-90, 0, 0),
                 (-1, 0, 0): (0, 0, 90),
                 (0, -1, 0): (180, 0, 0),
                 (0, 0, 0): (0, 0, 0)}
DEFAULT_ORIENTATION = (0, 0, 0)

class Lib(object):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)


current_file_path = os.path.abspath(__file__)
current_file_path_parts = current_file_path.split(os.path.sep)
current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
SHAPES_LIB_JSON_FILE_PATH = os.path.join(current_file_dir, 'data.json')


# LIB_INSTANCE = Lib()
