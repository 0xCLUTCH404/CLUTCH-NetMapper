# CLUTCH-NetMapper

**Windows x64 (desktop or laptop):** go to [Releases](https://github.com/0xCLUTCH404/CLUTCH-NetMapper/releases), choose the newest Windows desktop preview, verify its published `SHA256SUMS.txt`, and launch `CLUTCH-NetMapper.exe`. No Python source checkout or separate installer is required. The executable is unsigned and experimental.


## CLUTCH Studio — development preview

**Network inventory and topology.** Import and normalize IPv4/IPv6 assets, group logical segments, check declared CIDR scope, visualize explicit relationships and compare inventories.

Select examples/inventory.csv with scope 192.0.2.0/24,2001:db8::/64, then use examples/relationships.csv for topology and examples/current.csv for drift.

See [Studio operator guide](docs/STUDIO.md) for workflow, limitations and verification. This is an experimental local workspace, not a production security product.
Launch with `python desktop.py`; the original interface is available with `python desktop.py --classic` and the CLI is unchanged.

## Windows desktop

For development from source, download and extract the repository, then double-click `Launch-Windows.cmd` (Python 3.10+ with Tk and the Windows Python launcher required), or run `python desktop.py`. The red, white and black interface uses the same CLI engine, runs analysis in a worker thread and supports copying and exporting reports. The terminal commands below remain available.

To build locally, run `Build-Windows.cmd` (installs PyInstaller 6.14.2 and creates `dist/CLUTCH-NetMapper.exe`). The [Windows Actions workflow](https://github.com/0xCLUTCH404/CLUTCH-NetMapper/actions/workflows/desktop-windows.yml) is intended to build a downloadable executable artifact; check its status before downloading. Review reports before sharing.

### 🇬🇧 English · Split a /24 into four /26s

> `192.0.2.0/24` → `.0/26`, `.64/26`, `.128/26`, `.192/26`

Changing the prefix from /24 to /26 creates four blocks of 64 addresses. NetMapper calculates those ranges offline and can do the same for IPv6.

### 🇫🇷 French · Découper un /24 en quatre /26

Avec deux bits de plus dans le préfixe, on obtient quatre sous-réseaux. Chacun couvre 64 adresses, par exemple de `192.0.2.0` à `192.0.2.63` pour le premier. Le calcul se fait hors ligne.

## Usage
```sh
python main.py 192.168.1.0/24
python main.py 2001:db8::/64 --output report.json
python main.py 192.0.2.0/24 --subnet-prefix 26 --limit 4
```

Python 3.10 or later. Reports go to standard output by default. With
`--output`, a complete report replaces the destination file after CIDR
validation and a successful temporary write. Invalid input exits with status
2. An output error exits with status 1.

Subnet planning shows the total number of equal-sized subdivisions and
previews the first 16 in address order. Set the preview size with the limit
option (1 to 1024). Use `--offset` to jump directly to a zero-based subnet index.
The report's `subnet_next_offset` gives the next index to pass to `--offset`, or
`null` when the preview reaches the end. The calculation runs offline and previews even very
large IPv6 plans without enumerating the full range.

Use `--decimal-strings` when the receiving application cannot represent large
JSON integers exactly. Integer fields become decimal strings and `null`
remains `null`. The default output continues to use JSON numbers.

— **CLUTCH0x**

Repeat `--contains ADDRESS` to report whether each IP belongs to the input CIDR.
Membership is checked against the parent network, including in subnet preview mode.

Use `--strict` to reject a CIDR with nonzero host bits. The default normalizes it to the network address.

## Documentation and contributing

- [Architecture](ARCHITECTURE.md) · [Technical guide](docs/technical-guide.md)
- [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
- [CI runs](https://github.com/0xCLUTCH404/CLUTCH-NetMapper/actions)


## Windows Desktop Preview

![CLUTCH-NetMapper Windows interface](docs/screenshots/CLUTCH-NetMapper.webp)

*Preview with CLUTCH logo added to the original screenshot; updated runtime capture pending.*

### Advanced Studio workflow

Use **Topology resilience** on imported inventory and relationship CSVs. It identifies connected components, isolated assets, cross-segment neighbors, bridge links and articulation nodes using an iterative graph algorithm. These properties describe the declared topology, not actual network failover.
