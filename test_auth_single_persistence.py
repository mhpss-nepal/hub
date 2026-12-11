"""Lock for the 11 Dec 2026 sign-out loop.

Every hub page that signs in must keep the session in ONE browser store
(Firebase's default: IndexedDB, localStorage only as fallback). The old code
switched stores at every page load (getAuth -> setPersistence(browserLocal)),
so two open hub pages of the same site erased each other's session and the
visible page dropped to "Signed out" while the server received hundreds of
profile/access calls per minute.
"""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent
AUTH_FILES = [
    ROOT / "review-current-v51" / "current-auth.js",
    ROOT / "review-baseline-v47" / "assets" / "baseline-auth.js",
    ROOT / "review-analytics-v48" / "assets" / "baseline-auth.js",
]


def code(path):
    text = path.read_text(encoding="utf-8")
    return re.sub(r"//[^\n]*", "", text)


class SinglePersistence(unittest.TestCase):
    def test_no_store_switch_at_load(self):
        for f in AUTH_FILES:
            src = code(f)
            self.assertNotIn("setPersistence(", src, f.name)
            self.assertNotIn("browserLocalPersistence", src, f.name)
            self.assertNotIn("initializeAuth(", src, f.name)

    def test_default_auth_kept(self):
        for f in AUTH_FILES:
            self.assertIn("api.getAuth(", code(f), f.name)

    def test_no_other_page_switches_store(self):
        for f in ROOT.rglob("*.js"):
            if "node_modules" in f.parts or "tests" in f.parts:
                continue
            self.assertNotRegex(code(f), r"setPersistence\s*\(", str(f.relative_to(ROOT)))


if __name__ == "__main__":
    unittest.main()
