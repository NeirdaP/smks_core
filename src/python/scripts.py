import subprocess
from pathlib import Path

from smks_core.src.logging.singletons import LOGGER


def run_script_from_filepath(script_filepath: Path):
    """
    Function that allows to run any .py python script from a filepath.
    Args:
        script_filepath:

    Returns:

    """
    LOGGER.info(f'Running patch_file from: {script_filepath}.')
    try:
        with open(script_filepath, 'r') as script_file:
            script_content = script_file.read()
            # exec(script_content)
            # Use subprocess to run the script
            subprocess.run(['python', '-c', script_content], check=True)

    except subprocess.CalledProcessError as e:
        LOGGER.error(f"Error executing script '{script_filepath}': {e}")
    except Exception as e:
        LOGGER.error(f"Error reading script '{script_filepath}': {e}")
