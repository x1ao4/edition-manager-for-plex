import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_emp():
    spec = importlib.util.spec_from_file_location("emp_main", ROOT / "edition-manager-for-plex.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSslVerifyConfig(unittest.TestCase):
    def _run_init_with_ini(self, ini_text: str):
        emp = _load_emp()
        captured = {}

        def fake_get(url, **kwargs):
            captured["url"] = url
            captured["kwargs"] = kwargs
            resp = MagicMock()
            resp.json.return_value = {"MediaContainer": {"friendlyName": "TestPlex"}}
            return resp

        with tempfile.TemporaryDirectory() as td:
            cfg_dir = Path(td) / "config"
            cfg_dir.mkdir()
            (cfg_dir / "config.ini").write_text(ini_text, encoding="utf-8")
            with patch.object(emp, "__file__", str(Path(td) / "edition-manager-for-plex.py")),                  patch.object(emp.requests, "get", side_effect=fake_get):
                emp.initialize_settings()
        return captured, emp

    def test_verify_ssl_false_passes_verify_false_to_requests(self):
        captured, emp = self._run_init_with_ini(
            "[server]\naddress = https://192.168.1.90:32400\ntoken = tok\nverify_ssl = false\n\n[modules]\norder = Source\n"
        )
        self.assertIs(captured["kwargs"].get("verify"), False)

        # Also check update_movie and a metadata module honor verify_ssl = False
        with patch.object(emp.requests, "put") as mock_put:
            emp.update_movie("https://192.168.1.90:32400", "tok", {"ratingKey": "1", "title": "M"}, ["4K"], "en")
            self.assertIs(mock_put.call_args.kwargs.get("verify"), False)

        from modules import Bitrate
        with patch.object(Bitrate.requests, "get") as mock_mod_get:
            mock_mod_get.return_value.json.return_value = {"MediaContainer": {"Metadata": []}}
            try:
                Bitrate.get_Bitrate("https://192.168.1.90:32400", "tok", "1")
            except Exception:
                pass
            self.assertIs(mock_mod_get.call_args.kwargs.get("verify"), False)

    def test_verify_ssl_defaults_to_true_when_omitted(self):
        captured, _ = self._run_init_with_ini(
            "[server]\naddress = https://plex.example.com:32400\ntoken = tok\n\n[modules]\norder = Source\n"
        )
        self.assertIs(captured["kwargs"].get("verify"), True)


if __name__ == "__main__":
    unittest.main()
