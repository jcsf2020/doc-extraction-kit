"""Offline checks for the MIT CLI and generic form path."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import cli


class EndpointTests(unittest.TestCase):
    def test_loopback_allowed_and_remote_requires_explicit_opt_in(self):
        self.assertIsNone(cli.validate_endpoint("http://127.0.0.1:8080/v1/chat/completions"))
        self.assertIn("REFUSED", cli.validate_endpoint("https://example.org/v1/chat/completions"))
        self.assertIsNone(cli.validate_endpoint("https://example.org/v1/chat/completions", allow_remote=True))
        self.assertIn("unsupported endpoint scheme", cli.validate_endpoint("file:///tmp/response"))


class ResponseTests(unittest.TestCase):
    def test_json_object_and_fenced_json(self):
        expected = {"document_type": "form"}
        self.assertEqual(cli.parse_model_json(json.dumps(expected)), expected)
        self.assertEqual(cli.parse_model_json('```json\n{"document_type":"form"}\n```'), expected)

    def test_unparseable_response_is_flagged(self):
        self.assertEqual(
            cli.parse_model_json("not JSON"),
            {"_raw_model_output": "not JSON", "_parse_error": True},
        )

    def test_extract_sends_generic_prompt_and_text(self):
        response = Mock()
        response.json.return_value = {"choices": [{"message": {"content": '{"name":"Joana"}'}}]}
        with patch.object(cli.requests, "post", return_value=response) as post:
            result = cli.extract("Name: Joana", "Return JSON", "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(result, {"name": "Joana"})
        self.assertEqual(post.call_args.kwargs["json"]["messages"][1]["content"], "Name: Joana")
        self.assertEqual(post.call_args.kwargs["json"]["messages"][0]["content"], "Return JSON")


class CliTests(unittest.TestCase):
    def test_default_generic_profile_prints_json(self):
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "form.txt"
            document.write_text("Name: Joana", encoding="utf-8")
            output = io.StringIO()
            with patch("sys.argv", ["cli.py", "--input", str(document)]), patch.object(
                cli, "extract", return_value={"primary_name": "Joana"}
            ) as extract, redirect_stdout(output):
                status = cli.main()
            self.assertEqual(status, 0)
            self.assertEqual(json.loads(output.getvalue()), {"primary_name": "Joana"})
            self.assertEqual(extract.call_args.args[0], "Name: Joana")
            self.assertEqual(extract.call_args.args[1], cli.DEFAULT_SCHEMA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
