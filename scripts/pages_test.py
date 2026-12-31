"""Check that each sitemap entry has one canonical landing page."""
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

from build_pages import SITE_ROOT, SITE_BASE

ROOT = Path(__file__).resolve().parents[1]


class PageTests(unittest.TestCase):
    def test_page_limit_and_instance_links(self):
        pages = list(ROOT.glob("*.html")) + list((ROOT / "search").rglob("*.html"))
        self.assertLessEqual(len(pages), 100)
        instances = json.loads((ROOT / "catalog/instances.json").read_text())
        records = set()
        for path in (ROOT / "search/collection").glob("*/index.html"):
            content = path.read_text()
            ids = re.findall(r' id="([^"]+)"', content)
            self.assertEqual(len(ids), len(set(ids)), path)
            for identifier in re.findall(r'<section class="record" id="([^"]+)"', content):
                records.add((path.parent.name, identifier))
        self.assertEqual(records, {(i["collection"], i["id"]) for i in instances})

    def test_sitemap(self):
        urls = [loc.text for loc in ElementTree.parse(ROOT / "sitemap.xml").iterfind(".//{*}loc")]
        self.assertLessEqual(len(urls), 100)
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

    def test_topic_navigation(self):
        from html import unescape
        from urllib.parse import urljoin, urlsplit

        search = ROOT / "search"
        cache = {}
        for slug in ("coverage", "suites", "gaps", "experiments", "graphs"):
            page = (search / slug / "index.html").read_text()
            nav = page.split('<nav aria-label="Main">')[1].split("</nav>")[0]
            self.assertEqual(nav.count('aria-current="page"'), 1)
            for href in re.findall(r'href="([^"]+)"', page):
                link = urlsplit(urljoin(f"{SITE_BASE}/{slug}/", unescape(href)))
                if link.netloc != urlsplit(SITE_ROOT).netloc:
                    continue
                path = ROOT / link.path.lstrip("/")
                if path.is_dir():
                    path = path / "index.html"
                self.assertTrue(path.is_file(), (slug, href))
                if link.fragment:
                    if path not in cache:
                        cache[path] = set(re.findall(r' id="([^"]+)"', path.read_text()))
                    self.assertIn(link.fragment, cache[path], (slug, href))
        suites = json.loads((ROOT / "catalog/suites-v1.json").read_text())
        page = (search / "suites/index.html").read_text()
        self.assertEqual(set(re.findall(r'href="../\?suite=([^"]+)"', page)), set(suites))
