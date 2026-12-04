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
        # the small-number rule is applied by the server's summary; the page only draws what it is given
        self.assertIn('if(!S||S.suppressed)', GRIEF)
        # chips never name a palika under the threshold, even if a summary carried one
        self.assertIn('filter(([k,g])=>g.n>=MIN)', GRIEF)

    def test_live_banner_says_totals_only(self):
        self.assertTrue(re.search(r'Totals only: no name, phone number or single record is sent to this page', GRIEF))


    def test_no_sample_data_on_the_page(self):
        # 4 Dec 2026 (owner decision 2A): the invented sample is gone; nobody sees a figure that is not real
        for token in ('sampleSummary', 'Sample data', 'class="sample"', 'gmd.sample', 'rng(', 'const DATA', 'PALS'):
            self.assertNotIn(token, GRIEF, token)

    def test_three_states_and_no_figure_before_the_server_summary(self):
        self.assertIn('let S=null;', GRIEF)
        # render() draws nothing until a summary has arrived
        self.assertIn('function render(){if(!S)return;', GRIEF)
        # the figures sit in a block that stays hidden until the summary is in
        self.assertIn('<div id="gBody" hidden>', GRIEF)
        self.assertIn('id="gLoading"', GRIEF)
        self.assertIn('Loading the grief data', GRIEF)
        self.assertIn('id="gSignin" hidden', GRIEF)
        self.assertIn('data-i18n="gmd.signin.h">Sign in to see this page', GRIEF)
        self.assertIn('data-i18n="gmd.signin.p" data-i18n-html>Grief Mapping is for signed-in coordinators and the coordination team. Sign in on <a href="team.html">Team and access</a>, then come back to this page.', GRIEF)
        self.assertIn('id="gFail" role="alert" hidden data-i18n="gmd.fail">The grief data could not be loaded. Check the connection and reload the page.', GRIEF)
        # the only place the data block is shown is after a good summary
        self.assertEqual(GRIEF.count('done("data")'), 1)
        self.assertIn('S=s;', GRIEF)
        self.assertLess(GRIEF.index('S=s;'), GRIEF.index('done("data")'))
        # not signed in or no access -> the invitation; failure -> the error line
        self.assertIn('done("signin")', GRIEF)
        self.assertIn('done("fail")', GRIEF)

    def test_new_dictionary_keys_have_english_and_a_nepali_draft(self):
        # since 4 Dec 2026 (nepali-qc-4des2026) each has one English entry and one Nepali
        # machine draft, declared in _meta.source.machine
        d = (ROOT / 'assets' / 'i18n-strings.js').read_text(encoding='utf-8')
        machine = d[d.index("source: { machine: ["):d.index("human: [", d.index("source: { machine: ["))]
        for k in ('gmd.loading', 'gmd.signin.h', 'gmd.signin.p', 'gmd.fail', 'rdd.hl.checked'):
            self.assertEqual(len(re.findall(r'"%s":' % re.escape(k), d)), 2, k)
            self.assertIn('"%s",' % k, machine)

    def test_red_flag_card_counts_flags_not_care(self):
        # 4 Dec 2026 (owner): the card counts flags; it does not say the person was cared for
        self.assertNotIn('gmd.k.redS', GRIEF)
        self.assertNotIn('cared for the same day', GRIEF)
        self.assertIn('L("gmd.k.redNeed","need care the same day")', GRIEF)
        self.assertIn('L("gmd.k.red","Red flags")', GRIEF)

if __name__ == '__main__':
    unittest.main()
