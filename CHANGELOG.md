# Changelog

Every release of opencypher-graphtool: a tag `v<version>`, and an entry here, newest first.
Versions follow [semantic versioning](https://semver.org/). Before 1.0, a minor release (0.1 to
0.2) may change the public API, said so under **Changed** with what to do under **Upgrading**; a
patch release only fixes or adds without changing it.

The public API is what `opencypher_graphtool` exports (`OpenCypher`, the models and fields,
`Schema`, the stores, the errors), the openCypher the engine accepts, and the tables and ids it
writes (what a stored graph or keyspace needs to keep working).

## [Unreleased]

## [0.2.7] - 2026-12-09

### Added

- **`scripts/install_catalogue.py --dest <path>`**: where the copy goes in the project (default
  `docs/query-catalogue.md`), for a project that keeps it elsewhere, as sitelabs-partitioned-graph
  does (`docs/ui-and-querying/query-catalogue.md`). Without it, the script wrote a second copy and
  left the real one as it was.
- **`scripts/install_catalogue.py` reads the pin from `pyproject.toml`**, then `requirements.txt`,
  for a project that declares its dependencies there, as sitelabs-partitioned-graph does.

### Fixed

- **numpy is a declared dependency.** The package imports it (the procedures, at import time), but
  only graph-tool brought it, so since 0.2.5 made graph-tool optional, `import opencypher_graphtool`
  failed with `No module named 'numpy'` where neither was installed. `annotated-types`, which the
  models import, is declared too (pydantic already required it). `tests/test_dependencies.py`
  checks that every package the engine imports is declared.

## [0.2.6] - 2026-12-08

### Changed

- **The query catalogue no longer says the graph algorithm procedures always run in graph-tool.**
  On one machine they do; a project serving the console may run them its own way, as
  sitelabs-partitioned-graph does, at its partitions, whose servers have no graph-tool.
  Documentation only: no code changed.

## [0.2.5] - 2026-12-07

### Added

- **The package works without graph-tool**, except running a query on one machine. graph-tool has
  no build for a free-threaded Python (conda-forge), so a program on one that uses the parser,
  the schema, the ids, the values or the data models (sitelabs-partitioned-graph's partition
  servers) couldn't import this package. Every module now takes graph-tool's classes from
  `opencypher_graphtool._graph_tool`: graph-tool's own when it is installed, else stand-ins that
  no value is an instance of; making one (`OpenCypher` on a `Graph`) raises `GraphToolMissing`, an
  `ImportError` that names graph-tool. With graph-tool installed nothing changes.

## [0.2.4] - 2026-12-04

### Fixed

- **`gt.connectedComponents` and `gt.peerPressure` no longer depend on the order nodes were added.**
  A component's `componentId`, and a cluster's `cluster`, was the id of its node added first, and
  peer pressure broke a tie between labels for the one whose node was added first, so the same graph
  loaded in another order could name its groups differently and, for peer pressure, find other
  groups. A group is now named by the smallest id among its nodes, and a tie goes to the smallest
  id. In sitelabs-partitioned-graph, whose partitioned graph has no order, the distributed engine
  gives the same answers. On the karate club of the query catalogue, peer pressure with
  `maxIterations: 30` now finds three clusters, not one.

## [0.2.3] - 2026-12-04

### Fixed

- **Walking a node's relationships no longer pays for ending graph-tool's iterator.** graph-tool's
  edge iterators end with a C++ exception, whose cost reaching Python is about 0.1 ms on macOS and
  about 7.5 microseconds on Linux, whatever the node's degree. The engine ran one to its end for
  every node it expanded (`_incident`), and for every node `DELETE` checked or `DETACH DELETE`
  removed. Each list is now taken by the node's degree (`_all_edges`), so the iterator never reaches
  its end (about 1 microsecond a node on either): the same relationships, in the same order. In
  sitelabs-partitioned-graph, a two-hop query from a node of 10,000 neighbours: on macOS (locally)
  about 1.6 s before and 0.46 s after, and from 100 neighbours 15.7 ms and 4.9 ms; on Linux (the
  cloud, a c6i.large coordinator) the coordinator's work fell from about 640 ms to 580 ms, about
  10%. (0.2.2 put this cost down to starting an iterator; it is ending one.)

## [0.2.2] - 2026-11-26

### Fixed

- **Binding a schema to an empty graph is about 0.2 ms faster.** `Schema.bind` built its id index
  by walking the graph's vertices and edges, and starting graph-tool's iterators costs about
  0.1 ms each even with nothing to walk. A graph with no vertices (or no edges) is no longer
  walked. Every new engine on an empty graph pays it once: in sitelabs-partitioned-graph, every
  query, about a seventh of an indexed lookup's time at the coordinator.

## [0.2.1] - 2026-11-20

### Added

- **A row limit for a query,** `cy.max_rows` (off by default): the rows its clauses make (MATCH,
  UNWIND and CALL) and `range()`'s lists; past it, `QueryTooLarge` (an `OpenCypherError`), and a
  write is rolled back. A query's memory is mostly its rows, so this bounds it.
- A documentation site, https://sitelabs-com.github.io/sitelabs-opencypher-graphtool/, one per
  release, as the other sitelabs projects have: `docs/` (overview, modules, extension points, the
  query catalogue, development), `mkdocs.yml`, and `.github/workflows/mkdocs.yml`, which publishes
  it to GitHub Pages with mike. `python tools/docs.py` writes each page's menu and the site's
  sidebar. The query catalogue gets no menu, so the projects' copies of it don't change.

### Changed

- The docs name the graph database's repository as `sitelabs-graph-database`.

### Fixed

- **`cy.timeout` is checked inside UNWIND,** which makes rows without evaluating anything per row:
  `UNWIND range(1, 3000) AS a UNWIND range(1, 30000) AS b RETURN count(*)` ran to the end (and out
  of memory) whatever the timeout. UNWIND also hands its rows on in pieces of 512, not all of a
  chunk's at once.

## [0.2.0] - 2026-11-15

### Changed

- **Nodes and relationships,** as openCypher names them, everywhere in the API, the docs and the
  tests (graph-tool's own API underneath keeps its names): `VertexModel` / `EdgeModel` are
  `NodeModel` / `RelationshipModel`; `Schema` takes `node_labels`, `node_types` and
  `relationship_types`; the kinds are `"node"` and `"relationship"`.
- The project's links name the `sitelabs-com` GitHub account.

### Upgrading

- Rename the classes and `Schema`'s arguments in your code. What is stored keeps working: graphs
  saved with the old schema keys load, a keyspace with `reverse_vertex_ids` keeps using it (new
  ones get `reverse_node_ids`), and `MERGE` and the file import make the same ids as before
  (`tests/test_compatibility.py`).

## [0.1.7] - 2026-11-11

### Changed

- The query catalogue and the README call it the UI query console.

## [0.1.6] - 2026-11-09

### Changed

- The query catalogue (`docs/query-catalogue.md`) names no project that copies it, and a test
  checks it.

## [0.1.5] - 2026-11-08

### Added

- `scripts/install_catalogue.py` writes the query catalogue into a project, as it is at the tag the
  project pins, under a marker with the tag and the copy's sha256, which the projects' tests check.
- `tests/test_query_catalogue.py`: every query parses, the console's sections hold only reads and
  the writes section only writes, every parameter block is JSON.

### Changed

- The catalogue's code blocks are tagged `opencypher`.

## [0.1.4] - 2026-11-08

### Added

- `docs/query-catalogue.md`: 118 queries covering what the engine supports, against the karate
  club and citations sample graphs.

### Fixed

- `gt.shortestPath` with a config (`relationshipTypes`, `IN`, `BOTH`) returned the filtered view's
  edges, so returning the path, or `startNode()` / `endNode()` of its relationships, failed with
  "invalid edge descriptor". Each edge is now found again in the graph.

## [0.1.3] - 2026-11-04

### Added

- `OpenCypher.runner`, the class that runs a query, so a subclass can override its matching steps
  (`seed`, `filter_nodes`, `choose_start`).
- The `neighbourhood()` hook, called with the whole frontier before incident edges are read (once
  per hop, per level of a variable-length pattern, per BFS layer of `shortestPath()`, and in
  `degree()`), for a graph that is a cache of a remote one. It does nothing on a local graph.

### Changed

- Variable-length expansion is level-synchronous across all rows (one hook call per level); its
  results are unchanged.

## [0.1.2] - 2026-11-03

### Fixed

- Concurrent writes report each failure (`raise_on_first_error=False`), so the vector write
  back-off runs: the first refused write used to raise, which is why vector writes failed on
  Cassandra nodes with few cores. The CI workaround (`-XX:ActiveProcessorCount=8`) is gone; the
  integration tests take `CASSANDRA_PORT`.

## [0.1.1] - 2026-11-03

### Fixed

- Vector writes back off until the server's vector index accepts them: each retry halves the
  concurrency, down to one write at a time, and the log suggests a lower `vector_write_concurrency`
  (Cassandra 5.0's vector indexes refuse more simultaneous writes than about one per CPU core).

## [0.1.0] - 2026-11-03

### Added

- The openCypher engine as its own project, split out of sitelabs-graph-database into a package of
  modules (lexer, parser, planner and execution, models and schema, stores including Cassandra,
  graph functions, procedures), with its 103 tests. Gremlin's leftovers removed.

[Unreleased]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.7...HEAD
[0.2.7]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.6...v0.2.7
[0.2.6]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.5...v0.2.6
[0.2.5]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.4...v0.2.5
[0.2.4]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.7...v0.2.0
[0.1.7]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.6...v0.1.7
[0.1.6]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/sitelabs-com/sitelabs-opencypher-graphtool/releases/tag/v0.1.0
