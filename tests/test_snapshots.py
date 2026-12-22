import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"


def snapshot_fname(api_interface_name, page_no):
    file_suffix = "" if page_no == 1 else f"_page_{page_no}"
    return DATA_DIR / f"{api_interface_name}{file_suffix}.json"


def load_snapshot(api_interface_name, page_no):
    with open(snapshot_fname(api_interface_name, page_no), "r", encoding="utf8") as f:
        return json.load(f)


def read_app_ids(fname):
    with open(fname, "r", encoding="utf8") as f:
        return [int(line) for line in f.read().splitlines()]


class TestSnapshots(unittest.TestCase):
    def test_isteamapps_schema(self):
        data = load_snapshot("ISteamApps", 1)
        apps = data["applist"]["apps"]
        self.assertGreater(len(apps), 0)
        for app in apps:
            self.assertIsInstance(app["appid"], int)
            self.assertIsInstance(app["name"], str)

    def test_istoreservice_schema_and_pagination(self):
        page_no = 1
        num_apps = 0

        while True:
            data = load_snapshot("IStoreService", page_no)
            response = data["response"]
            apps = response["apps"]

            self.assertGreater(len(apps), 0)
            for app in apps:
                self.assertIsInstance(app["appid"], int)
                self.assertIsInstance(app["name"], str)
            num_apps += len(apps)

            have_more_results = response.get("have_more_results", False)
            self.assertIsInstance(have_more_results, bool)

            if not have_more_results:
                break

            self.assertTrue(
                snapshot_fname("IStoreService", page_no + 1).exists(),
                f"Missing snapshot page {page_no + 1}",
            )
            page_no += 1

        self.assertGreater(num_apps, 0)

    def test_main_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            shutil.copy(REPO_ROOT / "main.py", tmp_path)
            shutil.copytree(
                DATA_DIR, tmp_path / "data", ignore=shutil.ignore_patterns("*.txt")
            )

            result = subprocess.run(
                [sys.executable, "main.py"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[ISteamApps] #apps = ", result.stdout)
            self.assertIn("[IStoreService] #apps = ", result.stdout)

            isa_ids = read_app_ids(tmp_path / "data" / "ISteamApps_app_ids.txt")
            iss_ids = read_app_ids(tmp_path / "data" / "IStoreService_app_ids.txt")
            all_ids = read_app_ids(tmp_path / "data" / "all_app_ids.txt")

            self.assertIn(f"[ISteamApps] #apps = {len(isa_ids)}", result.stdout)
            self.assertIn(f"[IStoreService] #apps = {len(iss_ids)}", result.stdout)

            self.assertEqual(all_ids, sorted(set(isa_ids) | set(iss_ids)))
            self.assertIn(f"[merged] #unique appIDs = {len(all_ids)}", result.stdout)


if __name__ == "__main__":
    unittest.main()
