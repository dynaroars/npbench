import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import submissions


def issue(number, url="https://example.org/source"):
    return {"number": number, "title": submissions.PREFIX + "example.org",
            "body": "Source: " + url + "\r\n\r\nNotes", "created_at": "2026-01-01T00:00:00Z"}


class SubmissionTest(unittest.TestCase):
    def test_issue_format(self):
        self.assertEqual(submissions.source(issue(1)), "https://example.org/source")
        for url in ("http://example.org", "https://127.0.0.1/", "https://a:b@example.org",
                    "file:///tmp/local", "https://example.org:8000"):
            self.assertIsNone(submissions.source(issue(1, url)))
        self.assertIsNone(submissions.source(dict(issue(1), title="Other")))
        self.assertIsNone(submissions.source(dict(issue(1), pull_request={})))

    def test_retrieval_and_topics(self):
        url = "https://example.org/paper"
        metadata = {"retrievedUrl": url, "urlRetrievalStatus": "URL_RETRIEVAL_STATUS_SUCCESS"}
        data = {"title": "Example", "topics": ["Max-Cut"], "summary": "Table 1"}
        candidate = {"content": {"parts": [{"text": json.dumps(data)}]},
                     "urlContextMetadata": {"urlMetadata": [metadata]}}
        self.assertEqual(submissions.extract(candidate, url), data)
        with self.assertRaises(ValueError):
            submissions.extract(candidate, url + "/other")
        candidate["content"]["parts"][0]["text"] = '{"topics":["SAT"]}'
        with self.assertRaises(ValueError):
            submissions.extract(candidate, url)
        metadata["urlRetrievalStatus"] = "URL_RETRIEVAL_STATUS_ERROR"
        with self.assertRaises(ValueError):
            submissions.extract(candidate, url)

    def test_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "updates.json"
            path.write_text('{"Crossref":{"items":[]}}')
            issues = [issue(1), issue(2), issue(3, "https://example.org/other")]
            with patch.object(submissions, "analyze", side_effect=[{"title": "Test"}, None]) as model:
                self.assertEqual(submissions.refresh(path, issues), 0)
                self.assertEqual(submissions.refresh(path, issues), 0)
                self.assertEqual(model.call_count, 2)
            feed = json.loads(path.read_text())
            self.assertEqual(feed["Crossref"], {"items": []})
            self.assertEqual([r["issue"] for r in feed["Community"]["items"]], [1])
            submissions.refresh(path, [])
            self.assertEqual(json.loads(path.read_text())["Community"]["items"], [])

    def test_retry_after_new_links(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(submissions, "DAILY_LIMIT", 1):
            path = Path(tmp) / "updates.json"
            issues = [issue(1), issue(2, "https://example.org/other")]
            with patch.object(submissions, "analyze", side_effect=[OSError(), {"title": "Test"}]):
                with patch("sys.stderr"):
                    self.assertEqual(submissions.refresh(path, issues), 1)
                self.assertEqual(submissions.refresh(path, issues), 0)
            self.assertEqual(json.loads(path.read_text())["Community"]["items"][0]["issue"], 2)
