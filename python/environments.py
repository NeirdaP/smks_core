import os
import getpass


def get_current_user():
    """
    Return the current user using getpass.getuser().
    :return: current user
    :rtype: str
    """
    current_user = getpass.getuser()
    assert current_user, f'Expected current user name, got: {current_user}.'
    return current_user


def add_path_to_env_var(new_path, environment_variable_name):
    """
    Add given path to the environment variable that matches given
    environment_variable_name
    :param new_path: New os.path.abspath to be added
    :type new_path: str
    :param environment_variable_name: name if the environment variable to add
    new_path to
    :type environment_variable_name: str
    :raise ValueError: if given new_path already exists in environment variable
    """
    abs_path = os.path.abspath(new_path)
    paths = [os.path.abspath(_)
             for _ in os.environ[environment_variable_name].split(';')]
    if abs_path in paths:
        raise ValueError(f'Path {abs_path} already is in '
                         f'{environment_variable_name} environment variable')

    os.environ[environment_variable_name] += ';{}'.format(new_path)
    print(f'Adding {new_path} to os.environ[{environment_variable_name}] ...')
