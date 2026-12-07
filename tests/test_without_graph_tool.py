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

"""Without graph-tool (a free-threaded Python, for which conda-forge builds none), the package imports
and its parser, schema, ids and values work; running a query on one machine says graph-tool is
missing. Run in a fresh interpreter with graph-tool's import blocked."""
import subprocess
import sys
import textwrap
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"


def test_the_package_works_without_graph_tool_but_a_query_on_one_machine():
    code = textwrap.dedent("""
        import sys
        sys.modules["graph_tool"] = None                    # as if not installed
        import opencypher_graphtool as oc
        from opencypher_graphtool import parse, Schema, norm_id, OpenCypherError
        from opencypher_graphtool.values import _cmp, _eq
        from opencypher_graphtool._graph_tool import HAVE_GRAPH_TOOL, Vertex
        assert not HAVE_GRAPH_TOOL and not isinstance(object(), Vertex)
        assert type(parse("MATCH (p:Person {name: $n})-[:KNOWS]->(f) RETURN f.name")).__name__ == "Query"
        assert _eq(1, 1.0) and Schema() is not None
        try:
            oc.OpenCypher(oc._graph_tool.Graph(), None, Schema())
        except ImportError as ex:
            assert "graph-tool" in str(ex)
        else:
            raise AssertionError("a query on one machine ran without graph-tool")
        print("ok")
    """)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         env={"PYTHONPATH": str(SRC)})
    assert out.returncode == 0 and out.stdout.strip() == "ok", out.stderr
