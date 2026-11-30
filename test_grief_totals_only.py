"""Locks decisions Q3A and Q4 of 30 Nov 2026 for the Grief Mapping page.

Names and phone numbers given in a grief conversation are read only by the recording organisation
and the system administrators. The coordination view shows totals, down to palika level. The rule
that makes this real: if a person may not see a piece of data, it is not sent to their device. So
the dashboard asks the server for the summary (/grief/summary, totals only) and never for the
records (/grief/entries), even for an administrator; hiding fields in the browser would not count.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRIEF = (ROOT / 'grief.html').read_text(encoding='utf-8')


class GriefDashboardTotalsOnly(unittest.TestCase):
    def test_page_never_asks_for_records(self):
        self.assertNotIn('griefEntries', GRIEF)
        self.assertNotIn('/grief/entries', GRIEF)

    def test_page_asks_for_the_server_summary(self):
        self.assertIn('AccessAPI.griefSummary(', GRIEF)
        self.assertIn('s.protocol!=="grief-summary/1"', GRIEF)

    def test_no_record_fields_are_read_on_the_page(self):
        # the old live block read r.payload row by row; nothing on the page may touch a record
        for token in ('.payload', 'pName', 'pPhone', '.phone', 'recordedBy', 'enteredBy'):
            self.assertNotIn(token, GRIEF, token)

    def test_small_numbers_stay_hidden(self):
        self.assertIn('const MIN=5', GRIEF)
        self.assertIn('if(t.conversations<MIN)return{suppressed:true', GRIEF)
        self.assertIn('if(!S||S.suppressed)', GRIEF)
        # chips never name a palika under the threshold, even if a summary carried one
        self.assertIn('filter(([k,g])=>g.n>=MIN)', GRIEF)

    def test_live_banner_says_totals_only(self):
        self.assertTrue(re.search(r'Totals only: no name, phone number or single record is sent to this page', GRIEF))


if __name__ == '__main__':
    unittest.main()
