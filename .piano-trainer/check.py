"""Draws every file of the test suite and compares it with the recorded result.

    python3 .piano-trainer/check.py VEROVIO DATA_FOLDER            compare
    python3 .piano-trainer/check.py VEROVIO DATA_FOLDER --record   record a new result

VEROVIO is the command-line program. The options are those of doc/test-suite.py in Verovio.
"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent
RECORD = SUITE / ".piano-trainer" / "expected.json"
OPTIONS = {
    "adjustPageHeight": True, "breaks": "auto", "pageHeight": 2970, "pageWidth": 2100,
    "header": "none", "footer": "none", "scale": 40, "spacingStaff": 4, "xmlIdChecksum": True,
}
META = ".//{*}meiHead/{*}extMeta"


def arguments(source):
    """The options for one file, which can bring its own in extMeta"""
    options = dict(OPTIONS)
    if source.suffix == ".mei":
        options |= json.loads(ET.parse(source).getroot().findtext(META) or "{}")
    result = []
    for name, value in options.items():
        flag = "--" + re.sub("[A-Z]", lambda letter: "-" + letter[0].lower(), name)
        if isinstance(value, bool):
            result += [flag] if value else [flag, "false"]
        else:
            for item in value if isinstance(value, list) else [value]:
                result += [flag, item if isinstance(item, str) else json.dumps(item)]
    return result


def draw(program, data, source):
    """A checksum of the drawing and the timemap, or the word failed"""
    checksum = hashlib.sha256()
    for kind, ending in (("svg", "svg"), ("timemap", "json")):
        with tempfile.TemporaryDirectory() as folder:
            command = [program, "-r", data, "-t", kind, "-o", f"{folder}/out", *arguments(source)]
            code = subprocess.run([*command, str(source)], capture_output=True).returncode
            output = Path(f"{folder}/out.{ending}")
            if code != 0 or not output.exists():
                return "failed"
            # The version of Verovio is in the drawing
            checksum.update(re.sub(rb"Engraved by Verovio[^<]*", b"", output.read_bytes()))
    return checksum.hexdigest()[:16]


def main():
    program, data = sys.argv[1:3]
    sources = [
        path for path in sorted(SUITE.glob("[!.]*/*"))
        if path.is_file() and not path.name.startswith(".")
    ]
    with ThreadPoolExecutor() as pool:
        results = pool.map(lambda path: draw(program, data, path), sources)
    found = dict(zip((str(path.relative_to(SUITE)) for path in sources), results))
    if "--record" in sys.argv:
        RECORD.write_text(json.dumps(found, indent=1) + "\n")
        return 0
    expected = json.loads(RECORD.read_text())
    different = [name for name in sorted(found | expected) if found.get(name) != expected.get(name)]
    for name in different:
        print(f"{name}: expected {expected.get(name)}, found {found.get(name)}")
    print(f"{len(found)} files, {len(different)} different")
    return 1 if different else 0


if __name__ == "__main__":
    sys.exit(main())
