"""Locks the 19 Nov 2026 summary-first dashboard layout for the Referral Directory and Grief Mapping
pages, and checks the Excel download holds organisation-level data only."""
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DIR = (ROOT / 'directory.html').read_text(encoding='utf-8')
GRIEF = (ROOT / 'grief.html').read_text(encoding='utf-8')


class DirectorySummaryFirst(unittest.TestCase):
    def test_order_summary_findings_then_closed_database(self):
        i_heat, i_find, i_db = DIR.index('id="heat"'), DIR.index('id="find"'), DIR.index('<details class="panel2 rd-db" id="db">')
        self.assertTrue(i_heat < i_find < i_db)
        self.assertNotIn('id="db" open', DIR)

    def test_palika_lookup_comes_first_and_gaps_stay_neutral(self):
        """29 Nov 2026: the team read the page as a directory and could not find who works where.
        A palika lookup now sits above the heatmap; missing data is shown in neutral grey, never as
        a red zero, and protection services appear as a column only once a source records them.
        5 Dec 2026 (one code base): the columns are the groups of the Tool 4 codes (the three MSP blocks,
        first contact, recorded without a code); case management (28) sits inside "Focused support", so
        there is no separate protection column, and the protection note stays until a source records 28."""
        self.assertLess(DIR.index('id="look"'), DIR.index('id="heat"'))
        self.assertIn('function buildLook()', DIR)
        self.assertIn('const HG=GROUPS;', DIR)
        self.assertIn('const SVC=T4G.flatMap(g=>g.codes)', DIR)
        self.assertIn('if(protNone())F.push(L("rdd.f6"', DIR)
        self.assertNotIn('[0,"Protection services"', DIR)

    def test_heatmap_cells_open_the_organisations(self):
        self.assertIn('id="pick"', DIR)
        self.assertIn('function pickRows()', DIR)

    def test_excel_is_built_in_the_browser_from_the_public_seed(self):
        # the hub repository ignores *.xlsx on purpose; the workbook is made on click from the page data
        self.assertFalse(list((ROOT / 'data').glob('*.xlsx')))
        self.assertIn('id="xlsx"', DIR)
        self.assertIn('X.writeFile(wb,"referral-directory-unconfirmed-"', DIR)
        self.assertNotIn('Staff contacts', DIR)


class GriefSummary(unittest.TestCase):
    def test_small_palikas_hidden_and_labels_follow_the_form(self):
        self.assertIn('const MIN=5', GRIEF)
        self.assertIn('Ceremonies not yet held', GRIEF)
        self.assertIn('What is stopping funeral and mourning ceremonies', GRIEF)
        self.assertLess(GRIEF.index('id="heat"'), GRIEF.index('id="find"'))

    def test_palika_picker_is_visible(self):
        """29 Nov 2026: filtering by palika was only possible by tapping a table row; the palikas
        shown by name are now chips above the figures (same pattern as the directory's districts)."""
        self.assertIn('id="gTags" role="group" aria-label="Palika"', GRIEF)
        self.assertIn('filter(([k,g])=>g.n>=MIN)', GRIEF)  # chips never name a palika under the threshold


if __name__ == '__main__':
    unittest.main()
