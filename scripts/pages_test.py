"""Check that each sitemap entry has one canonical landing page."""
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from build_pages import SITE_ROOT, SITE_BASE

ROOT = Path(__file__).resolve().parents[1]


class PageTests(unittest.TestCase):
    def test_sitemap(self):
        urls = [loc.text for loc in ElementTree.parse(ROOT / "sitemap.xml").iterfind(".//{*}loc")]
        self.assertEqual(len(set(urls)), len(urls))
        self.assertIn(SITE_ROOT + "/", urls)
        self.assertNotIn(SITE_BASE + "/", urls)
        self.assertIn("Sitemap: " + SITE_ROOT + "/sitemap.xml", (ROOT / "robots.txt").read_text())
        for url in urls:
            self.assertTrue(url.startswith(SITE_ROOT + "/"))
            path = ROOT / url[len(SITE_ROOT) + 1:] / "index.html"
            page = path.read_text()
            self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"', page), [url])
            self.assertIn('<meta name="description" content="', page)

    def test_directory(self):
        home = (ROOT / "index.html").read_text()
        for problem in json.loads((ROOT / "catalog/problems.json").read_text()):
            self.assertIn(f'href="problem/{problem["id"]}/"', home)

        def metadata(path):
            text = path.read_text()
            return json.loads(text.split('<script type="application/ld+json">')[1].split("</script>")[0])

        catalog = metadata(ROOT / "index.html")
        self.assertEqual(catalog["@type"], "DataCatalog")
        for dataset in catalog["dataset"]:
            page = ROOT / dataset["url"][len(SITE_ROOT) + 1:] / "index.html"
            self.assertEqual(metadata(page)["@id"], dataset["@id"])
        for download in metadata(ROOT / "search/results/index.html")["distribution"]:
            self.assertTrue((ROOT / download["contentUrl"][len(SITE_ROOT) + 1:]).is_file())
