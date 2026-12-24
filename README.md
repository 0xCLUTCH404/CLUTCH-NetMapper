# CLUTCH-NetMapper

Summarize an authorized CIDR network without active scanning.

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
option (1 to 1024). The calculation runs offline and previews even very
large IPv6 plans without enumerating the full range.
