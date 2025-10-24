from smks_core.src.smks_utils.python.lists import get_list_extended

IMG_EXTS = ['.tiff', '.tif', '.exr', '.jpeg', '.jpg', '.png', '.tx']
VID_EXTS = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
AUD_EXTS = ['.mp3', '.wav', '.flac', '.aac']
IMG_EXTS_EXTENDED = get_list_extended(IMG_EXTS)
REPLACE_IF_EXISTS = 1
UPDATE_IF_EXISTS = 2
RENAME_IF_EXISTS = 3
SKIP_IF_EXISTS = 4

ENV_VAR_MATCHER = None
SEQ_MATCHER = None
