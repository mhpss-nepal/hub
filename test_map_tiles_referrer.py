"""8 Dec 2026: OpenStreetMap blocks tiles requested without a Referer ("Access blocked", 403, seen by Unity in Health).
Pages that keep <meta name=referrer no-referrer> must give the tile layer its own referrerPolicy (origin only)."""
import re,unittest
from pathlib import Path
H=Path(__file__).resolve().parent
class T(unittest.TestCase):
    def test_osm_tiles_send_origin(self):
        for p in list(H.glob("*.html")):
            s=p.read_text(encoding="utf-8")
            if "tile.openstreetmap.org" in s and 'content="no-referrer"' in s:
                for m in re.finditer(r"tileLayer\(\s*['\"]https://tile\.openstreetmap\.org[^)]*\)",s):
                    self.assertIn("referrerPolicy",m.group(0),p.name)
if __name__=="__main__":unittest.main()
