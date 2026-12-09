# Copyright 2026 Sitelabs.com
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Every package the engine imports is in pyproject.toml, or is graph-tool (conda-forge only, and
optional). graph-tool brings numpy with it, so an undeclared numpy only fails where graph-tool
isn't installed."""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "opencypher_graphtool"
MODULE_TO_DIST = {"cassandra": "cassandra-driver"}     # import name -> distribution name, where they differ
NOT_ON_PYPI = {"graph_tool"}


def imported_packages() -> set[str]:
    names = set()
    for path in SRC.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                names |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names.add(node.module.split(".")[0])
    return {n for n in names if n not in sys.stdlib_module_names and n != "opencypher_graphtool"}


def normalized(name: str) -> str:
    """A distribution name as PEP 503 compares them: annotated_types and annotated-types are one."""
    return re.sub(r"[-_.]+", "-", name).lower()


def declared() -> set[str]:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    reqs = list(project["dependencies"])
    for extra, deps in project.get("optional-dependencies", {}).items():
        if extra != "test":
            reqs += deps
    return {normalized(re.match(r"[A-Za-z0-9_.-]+", r).group(0)) for r in reqs}


def test_every_imported_package_is_declared():
    missing = {m for m in imported_packages() - NOT_ON_PYPI
               if normalized(MODULE_TO_DIST.get(m, m)) not in declared()}
    assert not missing, f"imported but not in pyproject.toml: {sorted(missing)}"
