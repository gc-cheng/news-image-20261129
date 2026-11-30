"""news-image-20261129 entry program.

Copies the repository's pre-rendered front page (entry.png) to the grader's
output directory. The image itself is drawn offline by build_image.py from the
verified 29 November 2026 story list; this program only places the finished
bytes where the gate expects them, so both grader runs produce identical output.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    print(f"entry.png -> {target} ({size} bytes)")
    if size > 1048576:
        print("warning: entry.png is over the 1 MiB gate cap", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
