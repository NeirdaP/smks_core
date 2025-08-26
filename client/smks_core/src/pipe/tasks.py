from smks_core.src.pipe.enums import TaskType
from smks_core.src.user_utils import get_task_type_from_user


def get_custom_task_type() -> TaskType:
    return get_task_type_from_user()
