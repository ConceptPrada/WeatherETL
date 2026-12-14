#!/usr/bin/env python3
"""
Run another script, capture its output (stdout + stderr),
print it live, and save it to a .txt file.
"""

import subprocess
import sys
from datetime import datetime
from pathlib import Path


def run_script(script_path: str, output_file: str = None) -> int:
    """
    Run a Python script, capture stdout+stderr, print live, and save to file.
    Returns the exit code of the script.
    """
    script_path = Path(script_path)
    if not script_path.exists():
        print(f"Error: script not found -> {script_path}", file=sys.stderr)
        return 1

    # Default output file name based on script name + timestamp
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"{script_path.stem}_{timestamp}.txt"

    captured = []

    header = (
        f"=== Run of: {script_path} ===\n"
        f"Started: {datetime.now().isoformat(timespec='seconds')}\n"
        f"{'-' * 60}\n"
    )
    print(header, end="")
    captured.append(header)

    # Use -u to force unbuffered output from the child
    process = subprocess.Popen(
        [sys.executable, "-u", str(script_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,   # merge stderr into stdout
        text=True,
        bufsize=1,
    )

    # Stream output line-by-line
    for line in process.stdout:
        print(line, end="")          # live to console
        captured.append(line)

    process.wait()
    exit_code = process.returncode

    footer = (
        f"{'-' * 60}\n"
        f"Finished: {datetime.now().isoformat(timespec='seconds')}\n"
        f"Exit code: {exit_code}\n"
    )
    print(footer, end="")
    captured.append(footer)

    # Save everything to the txt file
    Path(output_file).write_text("".join(captured), encoding="utf-8")
    print(f"\n[Output saved to: {output_file}]")

    return exit_code


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_and_capture.py <script_to_run.py> [output.txt]")
        sys.exit(1)

    script = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    sys.exit(run_script(script, out_file))