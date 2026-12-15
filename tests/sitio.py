"""Control local del catálogo y las URL autorizadas."""
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://gsagarraga.github.io/'
PROJECTS = ["como.votamos","mapa.cordoba","atlas.politicas.municipales","boletas.argentina","mapa-sanfrancisco","eltipodeboleta.importa","2612c"]
links = []
topics = set()


class Catalog(HTMLParser):
    def handle_starttag(self, tag, attrs):
        item = dict(attrs)
        if tag == 'a' and item.get('class') == 'row':
            links.append(item['href'])
            topics.add(item['data-topic'])
        if tag == 'a' and item.get('href', '').startswith('http'):
            assert item['href'] in allowed, 'Revisar destino del enlace'


allowed = {BASE + name + '/' for name in PROJECTS}
allowed.add('https://github.com/gsagarraga')
html = (ROOT / 'index.html').read_text(encoding='utf-8')
Catalog().feed(html)
assert links == [BASE + name + '/' for name in PROJECTS]
assert topics == {'Territorio', 'Elecciones', 'Gestión'}
assert f'>{len(links):02}</output>' in html
assert (ROOT / 'preview.png').is_file()
urls = [node.text for node in ElementTree.parse(ROOT / 'sitemap.xml').iterfind('.//{*}loc')]
assert urls == [BASE, *links]
subprocess.run(['node', '--check'], input=html.split('<script>')[1].split('</script>')[0], text=True, check=True)
print(len(links), 'proyectos verificados')
