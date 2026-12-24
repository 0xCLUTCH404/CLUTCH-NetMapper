# CLUTCH-NetMapper

Summarize an authorized CIDR network without active scanning.

## Usage
```sh
python main.py 192.168.1.0/24
python main.py 2001:db8::/64 --output report.json
```

Python 3.10 or later. Reports go to standard output by default. With
`--output`, a complete report replaces the destination file after CIDR
validation and a successful temporary write. Invalid input exits with status
2. An output error exits with status 1.
