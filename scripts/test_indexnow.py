import unittest
from unittest.mock import patch
import indexnow as m


class IndexNowTests(unittest.TestCase):
    def setUp(self):
        self.home = m.BASE + '/'
        self.ko = m.BASE + '/scorebinder/'
        self.en = m.BASE + '/scorebinder/en/'
        self.jam = m.BASE + '/jamtronome/'
        self.urls = {self.home, self.ko, self.en, self.jam}

    def test_html(self):
        self.assertEqual(m.select_urls(self.urls, self.urls, {'scorebinder/en/index.html'}), {self.en})

    def test_css(self):
        self.assertEqual(m.select_urls(self.urls, self.urls, {'scorebinder/style.css'}), {self.ko, self.en})

    def test_asset(self):
        self.assertEqual(m.select_urls(self.urls, self.urls, {'scorebinder/assets/a.webp'}), {self.home, self.ko, self.en})

    def test_no_change(self):
        self.assertEqual(m.select_urls(self.urls, self.urls, {'README.md'}), set())

    def test_added_removed(self):
        self.assertEqual(m.select_urls({self.home, self.en}, {self.home, self.ko}, set()), {self.ko, self.en})

    def test_full(self):
        self.assertEqual(m.select_urls(self.urls, self.urls, set(), True), self.urls)

    def test_foreign_host(self):
        with self.assertRaises(ValueError):
            m.sitemap_urls('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://other.test/</loc></url></urlset>')

    def test_submit_codes(self):
        for code in (200, 202, 403, 429):
            with self.subTest(code=code), patch.object(m, 'request', return_value=(code, b'', m.API)) as req:
                if code in (200, 202):
                    m.submit('abc', {self.home})
                else:
                    with self.assertRaises(RuntimeError):
                        m.submit('abc', {self.home})
                self.assertIn(b'"urlList"', req.call_args.args[1])


if __name__ == '__main__':
    unittest.main()
