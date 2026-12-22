"""Offline checks for the two static pages, using the Python standard library."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
HOME = 'https://henryb-gis.github.io/'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags, self.words = [], []
        self.feed((ROOT / path).read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, name, attrs):
        self.tags.append((name, dict(attrs)))

    def handle_data(self, data):
        self.words.append(data)

    def elements(self, tag):
        return [attrs for name, attrs in self.tags if tag == name]

    def links(self):
        return [a['href'] for a in self.elements('a')]

    def numbers(self):
        # Both pages use two fractional digits for noise, three for road
        # distances and locale-specific grouping for four-digit counts.
        text = ' '.join(self.words).replace('3D', '')
        return re.findall(r'[+−]?\d+(?:[.,]\d+)*', text)


class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en = Page('index.html')
        cls.de = Page('de/index.html')

    def test_language_links(self):
        for page, lang, url, other in [(self.en, 'en', HOME, HOME+'de/'),
                                       (self.de, 'de-AT', HOME+'de/', HOME)]:
            self.assertEqual(page.elements('html')[0]['lang'], lang)
            self.assertEqual([urljoin(url, a['href']) for a in page.elements('a')
                              if 'hreflang' in a], [other])
            self.assertEqual([a['href'] for a in page.elements('link')
                              if a['rel'] == 'canonical'], [url])
            self.assertEqual([urljoin(url, a['href']) for a in page.elements('link')
                              if a['rel'] == 'stylesheet'], [HOME+'style.css'])
        self.assertTrue((ROOT / 'style.css').is_file())

    def test_sections_and_labels(self):
        for page in [self.en, self.de]:
            ids = [a['id'] for _, a in page.tags if 'id' in a]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(len(page.elements('h1')), 1)
            for _, attrs in page.tags:
                for target in attrs.get('aria-labelledby', '').split():
                    self.assertIn(target, ids)
            for link in page.links():
                if link.startswith('#'):
                    self.assertIn(link[1:], ids)

    def test_projects_and_destinations(self):
        def destinations(page):
            return [url for url in page.links() if url.startswith('https://')]
        self.assertEqual(destinations(self.en), destinations(self.de))
        self.assertIn(HOME + 'Remotest_Point/', destinations(self.en))
        expected = ['noise-title', 'remote-title', 'tutor-title']
        for page in [self.en, self.de]:
            self.assertEqual([a['aria-labelledby'] for a in page.elements('article')], expected)
            self.assertEqual([url for url in page.links() if url.startswith(HOME)],
                             [HOME + 'Remotest_Point/', HOME + 'Remotest_Point/'])

    def test_featured_repositories(self):
        base = 'https://github.com/HenryB-GIS/'
        expected = {'msc-thesis-noise-mapping', 'Remotest_Point', 'AI-tutor-workflow',
                    'henryb-gis.github.io'}
        for page, folder in [(self.en, ROOT), (self.de, ROOT / 'de')]:
            self.assertEqual({url[len(base):].split('#')[0] for url in page.links()
                              if url.startswith(base)}, expected)
            for image in page.elements('img'):
                self.assertTrue(image['alt'].strip())
                self.assertTrue((folder / image['src']).is_file())

    def test_numbers_and_plot_agree(self):
        self.assertCountEqual(self.en.numbers(), [x.translate(str.maketrans(',.', '.,'))
                                                   for x in self.de.numbers()])
        def bars(page):
            return [d['style'] for d in page.elements('dd') if d.get('class') == 'track']
        self.assertEqual(len(bars(self.en)), 3)
        self.assertEqual(bars(self.en), bars(self.de))
