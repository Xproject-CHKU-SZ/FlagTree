"""Build a component wheel using the checkout's XPU package-data collector.

Usage: python check_wheel_member.py /path/to/FlagTree
Requires setuptools and wheel. Uses an inert staged member and no device.
"""
import argparse
import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source_tree", type=Path)
args = parser.parse_args()
source = args.source_tree / "python/setup_tools/utils/xpu.py"
tree = ast.parse(source.read_text())
node = next(n for n in tree.body if getattr(n, "name", "") == "collect_xpu_backend_package_data")
scope = {"Path": Path}
exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), scope)
with tempfile.TemporaryDirectory() as folder:
    project = Path(folder)
    backend = project / "triton/backends/xpu"
    member = "llvm19/bin/llvm-link"
    (backend / member).parent.mkdir(parents=True)
    for p in [project / "triton", project / "triton/backends", backend]:
        (p / "__init__.py").touch()
    (backend / "driver.c").write_text("/* package-data control */\n")
    (backend / member).write_bytes(b"staged linker fixture\n")
    data = scope["collect_xpu_backend_package_data"](SimpleNamespace(backend_dir=backend))
    setup = ("from setuptools import setup, find_packages\n"
             "setup(name='flagtree-member-check', version='0.0', packages=find_packages(), "
             "include_package_data=True, package_data={'triton.backends.xpu': " + repr(data) + "})")
    (project / "setup.py").write_text(setup)
    subprocess.run([sys.executable, "setup.py", "-q", "bdist_wheel"], cwd=project, check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with ZipFile(next((project / "dist").glob("*.whl"))) as z:
        assert "triton/backends/xpu/driver.c" in z.namelist()
        path = "triton/backends/xpu/" + member
        included = path in z.namelist()
        if included:
            assert z.read(path) == (backend / member).read_bytes()
    print(json.dumps({"staged": True, "manifest_lists_linker": member in data,
                      "component_wheel_contains_linker": included, "control_driver_c": True}))
