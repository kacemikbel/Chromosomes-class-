import subprocess
import sys
import os

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def run_detection_command(command_args):
    """
    Runs a subprocess command, captures stdout and stderr, and returns the output as a string.
    """
    try:
        result = subprocess.run(
            command_args,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",  # Force UTF-8 decoding
            errors="replace"   # Replace undecodable characters
        )
        out = result.stdout if result.stdout is not None else ""
        err = result.stderr if result.stderr is not None else ""
        return out + ("\n" + err if err else "")
    except subprocess.CalledProcessError as e:
        out = e.stdout if e.stdout is not None else ""
        err = e.stderr if e.stderr is not None else ""
        return out + ("\n" + err if err else "") + f"\n[Error] {e}"

if __name__ == "__main__":
    # Example usage: python run_detection.py python detect_chromosomes_app.py --image ... --output ...
    output = run_detection_command(sys.argv[1:])
    print(output) 