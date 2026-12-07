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

"""graph-tool's classes, from graph-tool when it is installed, else stand-ins.

    from opencypher_graphtool._graph_tool import Graph, Vertex, Edge

Every module takes graph-tool's classes from here. Without graph-tool (a free-threaded Python, for
which conda-forge builds none), the package still imports: its parser, values, schema, ids and data
models work, an `isinstance` check against a stand-in is False, and making one raises
GraphToolMissing, so a query run on one machine (OpenCypher) says plainly what is missing.
"""
from __future__ import annotations

try:
    from graph_tool import Edge, Graph, GraphView, Vertex
    HAVE_GRAPH_TOOL = True
except ImportError:
    HAVE_GRAPH_TOOL = False

    class GraphToolMissing(ImportError):
        """graph-tool is not installed: needed to run a query on one machine (OpenCypher)."""

    class _Missing:
        def __init__(self, *args, **kwargs):
            raise GraphToolMissing(f"{type(self).__name__} needs graph-tool, which is not installed "
                                   "(conda-forge has no build for a free-threaded Python)")

    class Graph(_Missing):
        pass

    class GraphView(_Missing):
        pass

    class Vertex(_Missing):
        pass

    class Edge(_Missing):
        pass
