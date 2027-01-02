# CLUTCH Studio — Network inventory and topology

## Workflow

Import and normalize IPv4/IPv6 assets, group logical segments, check declared CIDR scope, visualize explicit relationships and compare inventories.

Select examples/inventory.csv with scope 192.0.2.0/24,2001:db8::/64, then use examples/relationships.csv for topology and examples/current.csv for drift.

The analysis workspace runs in a worker thread. Search or sort the result table, navigate its pages, select an evidence row and review the chart/graph and explanatory notes. JSON exports use the versioned clutch-report/v1 schema; CSV exports contain result rows. The printable HTML report includes metrics, explanatory notes, metadata and up to 2,000 available evidence rows and relationships; the limits are shown explicitly. Open the HTML locally in a browser and use Print to save PDF. The presentation contains no scripts or external resources; sensitive text remains sensitive. Export destinations must not exist. Review outputs before sharing.

Use **Compare topologies** with a baseline inventory and relationship CSV, and a current inventory and relationship CSV. Each snapshot is validated independently. Relations are compared as ordered source, target and label triples: reversing a relation or changing its label is a removal and an addition; asset renames alone are not topology changes. The report includes prior/current endpoint names, counts and a graph of changed links. No host is contacted.

## Boundaries

No automatic discovery; graph links are supplied evidence, subnet groupings are logical, and absent assets are not necessarily offline.

Use only permitted data and trusted local directories. The desktop preview requires a successful platform build and further user acceptance testing.

## Verification

Run `python -m unittest discover -v` after installing the supported Python/Tk runtime.
