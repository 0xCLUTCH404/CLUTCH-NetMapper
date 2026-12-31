import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import write_report


SCRIPT = (Path(__file__).resolve().parents[1] / "src" / "main.py")


class ReportTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
        )

    def test_invalid_cidr_preserves_an_existing_file_and_creates_no_new_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory) / "existing.json"
            existing.write_bytes(b"keep this")
            absent = Path(directory) / "absent.json"
            for path in (existing, absent):
                result = self.run_cli("invalid", "--output", str(path))
                self.assertEqual(result.returncode, 2)
            self.assertEqual(existing.read_bytes(), b"keep this")
            self.assertFalse(absent.exists())

    def test_successful_export_matches_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            output.write_bytes(b"old report")
            on_disk = self.run_cli("2001:db8::/126", "--output", str(output))
            to_stdout = self.run_cli("2001:db8::/126", "--output", "-")
            self.assertEqual(on_disk.returncode, 0, on_disk.stderr)
            self.assertEqual(on_disk.stdout, "")
            self.assertEqual(to_stdout.returncode, 0, to_stdout.stderr)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), json.loads(to_stdout.stdout))

    def test_decimal_strings_preserve_large_ipv6_counts_and_offsets(self) -> None:
        args = ("::/0", "--subnet-prefix", "128", "--limit", "1",
                "--offset", str(2**128 - 2))
        default = self.run_cli(*args)
        lossless = self.run_cli(*args, "--decimal-strings")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(lossless.returncode, 0, lossless.stderr)
        self.assertEqual(json.loads(default.stdout)["subnet_total"], 2**128)
        report = json.loads(lossless.stdout)
        self.assertEqual(report["subnet_total"], str(2**128))
        self.assertEqual(report["subnet_next_offset"], str(2**128 - 1))
        self.assertEqual(report["subnet_preview"][0]["addresses"], "1")
        final = self.run_cli("::/0", "--subnet-prefix", "128", "--offset",
                             report["subnet_next_offset"], "--decimal-strings")
        self.assertEqual(final.returncode, 0, final.stderr)
        self.assertIsNone(json.loads(final.stdout)["subnet_next_offset"])

    def test_failed_replace_preserves_destination_and_cleans_up_temporary_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            output.write_bytes(b"old report")
            with patch.object(Path, "replace", side_effect=PermissionError("blocked")):
                with self.assertRaises(PermissionError):
                    write_report(output, "{}\n")
            self.assertEqual(output.read_bytes(), b"old report")
            self.assertEqual(list(Path(directory).iterdir()), [output])
