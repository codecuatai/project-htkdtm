"""Contract tests for the versioned Superset database and dashboard bundle."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from urllib.parse import quote
from zipfile import ZipFile

from build_bi_dashboard_bundle import DATASETS, build_bundle


class SupersetBundleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.previous_password = os.environ.get("ANALYTICS_RO_PASSWORD")
        self.previous_database = os.environ.get("DB_NAME")
        os.environ["ANALYTICS_RO_PASSWORD"] = "test:@/readonly?password"
        os.environ["DB_NAME"] = "learning_hub_test"
        self.temp_dir = tempfile.TemporaryDirectory()
        self.bundle_path = Path(self.temp_dir.name) / "smartedu-bi.zip"
        build_bundle(self.bundle_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()
        if self.previous_password is None:
            os.environ.pop("ANALYTICS_RO_PASSWORD", None)
        else:
            os.environ["ANALYTICS_RO_PASSWORD"] = self.previous_password
        if self.previous_database is None:
            os.environ.pop("DB_NAME", None)
        else:
            os.environ["DB_NAME"] = self.previous_database

    def _read_asset(self, archive: ZipFile, path: str) -> dict[str, object]:
        return json.loads(archive.read(f"smartedu_bi/{path}"))

    def test_datasource_uses_encoded_analytics_ro_credentials_and_safe_options(self):
        with ZipFile(self.bundle_path) as archive:
            database = self._read_asset(archive, "databases/analytics.yaml")

        uri = database["sqlalchemy_uri"]
        self.assertIn("analytics_ro:", uri)
        self.assertIn(quote("test:@/readonly?password", safe=""), uri)
        self.assertIn("@db:5432/learning_hub_test", uri)
        self.assertNotIn("learning_hub:", uri)
        for option in (
            "allow_ctas",
            "allow_cvas",
            "allow_dml",
            "allow_csv_upload",
            "expose_in_sqllab",
        ):
            self.assertIs(database[option], False)

    def test_every_dataset_exposes_provenance_and_refresh_fields_without_student_pii(self):
        with ZipFile(self.bundle_path) as archive:
            for dataset in DATASETS:
                asset = self._read_asset(archive, f"datasets/{dataset}.yaml")
                self.assertEqual(asset["schema"], "analytics")
                columns = {column["column_name"] for column in asset["columns"]}
                self.assertTrue({"environment", "source_name", "refreshed_at"} <= columns)
                self.assertFalse({"student_hash", "email", "full_name"} & columns)

    def test_dashboard_assets_keep_environment_filters_and_three_dashboard_names(self):
        with ZipFile(self.bundle_path) as archive:
            dashboards = [
                self._read_asset(archive, f"dashboards/{key}.yaml")
                for key in ("d1", "d2", "d3")
            ]

        self.assertEqual(len(dashboards), 3)
        self.assertTrue(all(dashboard["published"] for dashboard in dashboards))
        for dashboard in dashboards:
            filters = dashboard["metadata"]["native_filter_configuration"]
            self.assertTrue(any(item["name"] == "Môi trường" for item in filters))
            self.assertIn("REAL/SANDBOX/DEMO", dashboard["description"])

    def test_database_grants_are_narrow_and_verified_at_startup(self):
        sql = (Path(__file__).parents[1] / "analytics_readonly.sql").read_text(encoding="utf-8")
        normalized = " ".join(sql.split()).lower()
        grant_script = (Path(__file__).parents[1] / "analytics_grants.sh").read_text(encoding="utf-8")

        self.assertIn("grant usage on schema analytics to analytics_ro", normalized)
        self.assertIn("grant select on all tables in schema analytics to analytics_ro", normalized)
        self.assertIn("alter default privileges for role", normalized)
        self.assertIn("revoke create on schema public from public", normalized)
        self.assertIn("from pg_auth_members", normalized)
        self.assertIn("analytics_ro_permissions_ok", normalized)
        self.assertIn("has_table_privilege('analytics_ro', relation.oid, 'delete')", normalized)
        self.assertIn('max_attempts="${ANALYTICS_SCHEMA_WAIT_ATTEMPTS:-60}"', grant_script)
        self.assertIn("analytics.v_bi_d3_ndcg_at_5", grant_script)


if __name__ == "__main__":
    unittest.main()
