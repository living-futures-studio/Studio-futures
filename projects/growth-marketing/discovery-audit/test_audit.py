import unittest
from audit import page_summary, robots_summary, sitemap_summary

def response(body, content_type="text/html", status=200):
    return {"status": status, "content_type": content_type, "body": body, "truncated": False, "x_robots_tag": []}

class AuditTests(unittest.TestCase):
    def test_metadata(self):
        p=page_summary(response('<title>Research &amp; action</title><meta name="description" content="Real evidence"><meta name="robots" content="noindex"><link rel="canonical" href="https://example.org/x"><h1>One <em>question</em></h1>'))
        self.assertEqual(p["title"],"Research & action")
        self.assertEqual(p["h1"],["One question"])
        self.assertEqual(p["robots_meta"]["robots"],["noindex"])
        self.assertEqual(p["canonicals"],["https://example.org/x"])
    def test_missing(self):
        p=page_summary(response("<html><body>nothing</body></html>"))
        self.assertEqual(p["canonicals"],[]); self.assertEqual(p["title"],"")
    def test_denied(self):
        self.assertFalse(page_summary(response("",status=403))["metadata_checked"])
    def test_non_html(self):
        self.assertFalse(page_summary(response("{}", "application/json"))["metadata_checked"])
    def test_robots_explicit(self):
        r=robots_summary(response("User-agent: OAI-SearchBot\nDisallow: /private\n\nUser-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /","text/plain"),"https://example.org",["/","/private"])
        self.assertTrue(r["rules_by_path"]["/"]["OAI-SearchBot"])
        self.assertFalse(r["rules_by_path"]["/private"]["OAI-SearchBot"])
        self.assertFalse(r["rules_by_path"]["/"]["GPTBot"])
    def test_robots_html_fallback(self):
        self.assertFalse(robots_summary(response("<html>oops</html>"),"https://example.org",["/"])["parsed"])
    def test_robots_missing_unknown(self):
        self.assertFalse(robots_summary(response("",status=404),"https://example.org",["/"])["parsed"])
    def test_sitemap_namespace(self):
        r=sitemap_summary(response('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.org/</loc></url></urlset>',"application/xml"))
        self.assertEqual(r["urls"],["https://example.org/"])
    def test_sitemap_not_xml(self):
        self.assertFalse(sitemap_summary(response("<html>fallback</html>"))["parsed"])

if __name__ == "__main__":
    unittest.main()
