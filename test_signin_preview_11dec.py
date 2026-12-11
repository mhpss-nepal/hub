"""Lock for the device sign-in preview (owner decisions 11 Dec 2026): one-time code in the #fragment only,
removed from the address at once; passkey first, PIN and email link as fallbacks; same single auth store."""
import pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parent
PAGE = (ROOT / "signin.html").read_text(encoding="utf-8")
JS = (ROOT / "assets" / "signin.js").read_text(encoding="utf-8")
AUTH = (ROOT / "review-current-v51" / "current-auth.js").read_text(encoding="utf-8")


class SignInPreview(unittest.TestCase):
    def test_code_only_in_fragment_and_stripped(self):
        self.assertIn("#enter=", JS)
        self.assertNotRegex(JS, r"[?&]enter=")
        self.assertIn("history.replaceState({}, document.title, location.pathname + location.search)", JS)

    def test_uses_shared_auth_and_no_store_switch(self):
        self.assertIn('src="review-current-v51/current-auth.js"', PAGE)
        self.assertNotIn("setPersistence(", JS)
        self.assertIn("signInWithCustomToken(auth, customToken)", AUTH)

    def test_qr_library_is_local(self):
        self.assertIn('src="assets/vendor/qrcode-generator-1.4.4.js"', PAGE)
        self.assertTrue((ROOT / "assets" / "vendor" / "qrcode-generator-1.4.4.js").exists())

    def test_three_ways_in_and_inapp_notice(self):
        for s in ["Sign in with fingerprint or face", "Email and PIN", "Email me a sign-in link", "Open in Chrome"]:
            self.assertIn(s, PAGE)
        self.assertIn("noindex", PAGE)

    def test_pin_minimum(self):
        self.assertIn('minlength="6"', PAGE)


if __name__ == "__main__":
    unittest.main()
