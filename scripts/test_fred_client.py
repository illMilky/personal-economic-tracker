import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from fred_client import observations

class FredTests(unittest.TestCase):
    def test_public_csv(self):
        with patch.dict("os.environ", {"FRED_API_KEY": ""}):
            self.assertEqual(observations("TEST", lambda _: "DATE,TEST\n2026-01-01,1\n2026-01-02,.\n")[0], [("2026-01-01", 1.0)])
    def test_api_history_and_public_attribution(self):
        def fetch(url):
            self.assertIn("api.stlouisfed.org/fred/series/observations?", url)
            return json.dumps({"count":3,"observations":[{"date":"2026-01-03","value":"3"},{"date":"2026-01-01","value":"1"},{"date":"2026-01-02","value":"."}]})
        with patch.dict("os.environ", {"FRED_API_KEY": "test-key"}):
            rows,url=observations("TEST",fetch)
            self.assertEqual(rows,[("2026-01-01",1.0),("2026-01-03",3.0)])
            self.assertNotIn("test-key",url)
    def test_auth_error_redacts_key(self):
        def fetch(url):
            raise HTTPError(url,403,"Forbidden",{},None)
        with patch.dict("os.environ", {"FRED_API_KEY": "test-key"}):
            with self.assertRaisesRegex(RuntimeError,"FRED authenticated API failed \\(HTTP 403\\)") as error:
                observations("TEST",fetch)
            self.assertNotIn("test-key",str(error.exception))
    def test_incomplete_api_history(self):
        with patch.dict("os.environ", {"FRED_API_KEY": "test-key"}):
            with self.assertRaises(RuntimeError):
                observations("TEST",lambda _:json.dumps({"count":2,"observations":[{"date":"2026-01-01","value":"1"}]}))
if __name__=="__main__":
    unittest.main(verbosity=2)
