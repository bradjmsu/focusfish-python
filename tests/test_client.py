import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from focusfish import FocusFishClient, FocusFishError


class _MockHandler(BaseHTTPRequestHandler):
    last_request = {}

    def do_GET(self):
        _MockHandler.last_request = {
            "method": "GET",
            "path": self.path,
            "api_key": self.headers.get("X-API-Key"),
        }
        if self.path == "/api/v1/account/whoami":
            self._send(200, {"status": "ok", "account": "example"})
        elif self.path == "/api/v1/jobs/job-123":
            self._send(200, {"job_id": "job-123", "status": "completed"})
        else:
            self._send(404, {"detail": "Not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        _MockHandler.last_request = {
            "method": "POST",
            "path": self.path,
            "api_key": self.headers.get("X-API-Key"),
            "body": body,
        }
        if self.path == "/api/v1/evaluate/classify":
            self._send(200, {"bucket": body["buckets"][0], "domain": body.get("domain")})
        else:
            self._send(401, {"detail": "Invalid API key"})

    def _send(self, code, payload):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format, *args):
        return


class TestFocusFishClient(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _MockHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_requires_api_key(self):
        with self.assertRaises(ValueError):
            FocusFishClient(api_key="", base_url=f"http://127.0.0.1:{self.port}")

    def test_whoami_and_job(self):
        client = FocusFishClient(api_key="fai_example_key", base_url=f"http://127.0.0.1:{self.port}")
        res = client.whoami()
        self.assertEqual(res["status"], "ok")
        self.assertEqual(_MockHandler.last_request["api_key"], "fai_example_key")

        job = client.get_job("job-123")
        self.assertEqual(job["status"], "completed")

    def test_classify_omits_none_and_sends_json(self):
        client = FocusFishClient(api_key="fai_example_key", base_url=f"http://127.0.0.1:{self.port}")
        res = client.evaluate_classify(
            domain="example.com",
            buckets=["B2B SaaS", "Agency"],
            question=None,
        )
        self.assertEqual(res["bucket"], "B2B SaaS")
        self.assertNotIn("question", _MockHandler.last_request["body"])

    def test_error_raises_focusfish_error(self):
        client = FocusFishClient(api_key="fai_example_key", base_url=f"http://127.0.0.1:{self.port}")
        with self.assertRaises(FocusFishError) as ctx:
            client.company_profile(domain="example.com")
        self.assertEqual(ctx.exception.status_code, 401)
        self.assertIn("Invalid API key", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
