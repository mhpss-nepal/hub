#!/usr/bin/env python3
"""Check every machine-drafted Nepali string against the lessons of the proofreading rounds.

Source of the rules: `Nepali Translation Reference/Nepali Translation Lessons - Proofreading
Rounds to 21Nov2026.md` (sections 3-5: CMC-Nepal clinical reviewer, forms round 1, 20-21 Nov
2026, and IEC Chapter 1 SAFETY rows, 15 Nov 2026) and `Nepali Translation Lessons - IEC Review
Rounds to 7Dec2026.docx` (section 3: series terms and punctuation decided by the Nepali clinical
reviewer on 6 Dec 2026, reference status). This script lists deviations; it does not rewrite anything.

  python3 tools/nepali-lessons-check.py            # report; exit 1 if a blocking rule fails
  python3 tools/nepali-lessons-check.py --all      # also list the advisory notes
  python3 tools/nepali-lessons-check.py --checked  # only the keys shown without the machine notice

Blocking (exit 1):
  B1 protected wording (phq9.item*, consent.*, safeguard.*, clinical.*) carries a machine draft
  B2 a {placeholder} or an HTML tag differs between English and Nepali
  B3 a reviewer-settled term is drafted the other way (e.g. -> उदाहरणका लागि; counsellor ->
     परामर्शकर्ता; step -> चरण; trust -> विश्वास; funding partner -> आर्थिक साझेदार; pin -> स्थान चिन्ह)
  B4 a short answer option says होइन where the reviewer answered with the verb (lesson 1)
  B5 an English full sentence whose Nepali does not end with the danda, ? or !
  B6 English words left in the Nepali (other than acronyms, names and codes kept on purpose)
  B8 a Latin full stop ends a Nepali sentence (use the danda ।; clinical reviewer, IEC round 2)
  B7 one English term, one Nepali term across the system (service point, Referral Directory, field
     forms, red flag), so the menu, the forms and the dashboards say the same thing
Advisory (listed with --all):
  A1 open term conflicts the approvers still have to decide (responder; device उपकरण / फारम)
  A3 no space before । or ? (reference rule of 6 Dec 2026: always a space; a non-breaking space
     in layouts). Listed, not blocking, until the existing strings are converted
  A2 a long English sentence (11+ words) drafted much shorter than the English (lesson: 52% of
     long sentences were rewritten, usually longer)
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = ("global.window={};global.document={querySelectorAll:()=>[],querySelector:()=>null};"
      "require(%r);require(%r);const S=window.I18N_STRINGS;"
      "process.stdout.write(JSON.stringify({en:S.en,ne:S.ne,machine:S._meta.source.machine,human:S._meta.source.human||[],checked:S._meta.source.checked||[]}))")
STRINGS = ROOT / "assets/i18n-strings.js"
EXTRA = ROOT / "assets/landing-strings.js"
if "--strings" in sys.argv:
    # check another copy of the dictionary (e.g. the public website's assets/i18n-strings.js)
    STRINGS = Path(sys.argv[sys.argv.index("--strings") + 1]).resolve()
    EXTRA = STRINGS.parent / "landing-strings.js"
    if not EXTRA.exists():
        EXTRA = STRINGS
D = json.loads(subprocess.check_output(["node", "-e", JS % (str(STRINGS), str(EXTRA))]))
CHECKED = D["checked"]
EN, NE, MACHINE = D["en"], D["ne"], D["machine"]

PROTECTED = ("phq9.item", "consent.", "safeguard.", "clinical.")
# reviewer-settled terms (lessons section 3 row 7 and section 5 rule 7)
TERMS = [
    (r"\be\.g\.", "जस्तै", "उदाहरणका लागि"),
    (r"\bcounsell?or", "परामर्शदाता", "परामर्शकर्ता"),
    (r"\bsteps?\b", "कदम", "चरण"),
    (r"\btrust", "भरोसा", "विश्वास"),
    (r"\bfunding partner", "कोष साझेदार", "आर्थिक साझेदार"),
    (r"\bfunding partner", "दाता साझेदार", "आर्थिक साझेदार"),
    (r"\bpin\b", "पिन", "स्थान चिन्ह"),
    # series terms decided by the Nepali clinical reviewer, 6 Dec 2026 (reference; lessons of 7 Dec, section 3)
    (r"\bdistressing experience", "नराम्रो घटना", "पीडादायी अनुभव"),
    (r"\bdistressing experience", "दुःखद अनुभव", "पीडादायी अनुभव"),
    (r"\bdistressing experience", "अप्ठ्यारो परिस्थिति", "पीडादायी अनुभव"),
    (r"\bmissing (persons?|people|relatives?|family|loved)", "हराएको", "बेपत्ता"),
    (r"\bgrie(f|ving)", "दुःख", "शोक"),
    (r"\bcommon reactions?", "स्वाभाविक प्रतिक्रिया", "सामान्य प्रतिक्रिया"),
    (r"\bhealth talk", "स्वास्थ्य कुराकानी", "स्वास्थ्यसम्बन्धी छलफल"),
    (r"^what (can )?helps?\b", "केले सहयोग गर्छ", "कस्तो कुराले सहयोग गर्न सक्छ"),
    (r"^what (can )?helps?\b", "के गर्दा सहयोग पुग्छ", "कस्तो कुराले सहयोग गर्न सक्छ"),
]
# one term across the system (29 Nov 2026 review)
CONSISTENT = [
    (r"\bservice points?\b", "सेवा बिन्दु", "सेवा केन्द्र"),
    (r"\breferral directory\b", "डाइरेक्टरी", "रेफरल निर्देशिका"),
    (r"\bfield forms?\b", "क्षेत्रीय फारम", "फिल्ड फारम"),
    (r"\bred flags?\b", "रातो संकेत", "खतराको संकेत"),
]
# Latin words allowed inside Nepali: acronyms, product and organisation names, codes, units
ALLOWED = set("""MHPSS PHQ-9 PHQ 5Ws Ws WHO EDCD MoHFS CSV GBV PFA IASC UNICEF UNFPA IOM OCMC CMC CMC-Nepal TPO
KOSHISH CWIN SaMi NRCS HIG mhGAP SUI MSP TWG ID URL QR PDF Excel WhatsApp Kohrt et al BMC Psychiatry
PRIME AD BS GPS SMS Wi-Fi OK ENG NEP IEC NDRRMA SORMAS DoHS HEOC Rasuwa Nuwakot Kathmandu Dhading
Chitwan Bhote Koshi Sindhupalchok Referral Pathway Google Firestore GitHub Uttargaya Gosaikunda Kalika
Psychosocial Counselling Clinical Referral Protection Specialised Humanitarian CC BY-NC-SA IGO BY-IGO
Intervention Guide Box
Prasashan Onlinekhabar UNDP OCHA ReliefWeb HDX OpenStreetMap Nawalparasi Bardaghat Susta East Lagankhel
Nepal Telecom TPO Sherchan Samuel Marahatta Chase Sidgel Inter-Agency Standing Committee Reference Group Network
Journal International Mental Health Systems South-East Asia Public Situation Report Flash Appeal Common Operational
Dataset Survey Department Resident Coordinator Office Ministry Home Affairs Official Disaster Relief National Risk
Reduction Management Authority Psychological First Aid aid first guide for field workers Guidelines on and in Emergency
Settings Minimum Service Package of the administrative boundaries""".split())
# names of organisations, places, publications and documents, kept as their publishers print them
# Technical MHPSS service vocabulary kept in English on purpose (project rule: clinical and technical
# terms are not machine-translated; Referral Directory decision of 29 Nov 2026)
TECH = set("psychosocial counselling clinical specialised mental health care support services service assessment screening".split())
# MHPSS service and service-group names stay English on purpose (29 Nov 2026 dashboards decision)


def placeholders(s):
    return sorted(re.findall(r"\{\w+\}", s)), sorted(re.findall(r"</?[a-zA-Z][^>]*>", s))


def strip_tags(s):
    return re.sub(r"<[^>]+>", " ", s)


def latin_words(s):
    s = re.sub(r"<a\b[^>]*>[^<]*</a>", " ", s)  # titles of linked publications, as their publishers print them
    s = strip_tags(s)
    s = re.sub(r"\([A-Za-z][A-Za-z ,\-]*\)", " ", s)  # rule 6: English or acronym in brackets after the Nepali term
    s = re.sub(r"“[^”]*”", " ", s)  # verbatim quotations kept in the language they were published in
    s = re.sub(r"[’']s\b", " ", s)  # possessive of an English name
    s = s.replace("Ministry of Health and Food Safety", " ")  # the ministry's bilingual name (project naming table)
    s = re.sub(r"\{\w+\}|&\w+;|https?://\S+|[\w.+-]+@[\w.-]+|\b[\w-]+\.(org|com|np|gov|html)\S*", " ", s)
    return re.findall(r"[A-Za-z][A-Za-z\-]*[A-Za-z]|[A-Za-z]", s)


SCOPE = MACHINE
if "--checked" in sys.argv:
    SCOPE = [k for k in MACHINE if k in set(CHECKED)]
if "--keys" in sys.argv:
    # limit the check to the keys a set of live pages uses (one key per line, or a JSON list)
    raw = Path(sys.argv[sys.argv.index("--keys") + 1]).read_text(encoding="utf-8")
    want = set(json.loads(raw)) if raw.lstrip().startswith("[") else {l.strip() for l in raw.splitlines() if l.strip() and not l.startswith("#")}
    SCOPE = [k for k in MACHINE if k in want]

blocking, advisory = [], []
for k in SCOPE:
    en, ne = EN.get(k), NE.get(k)
    if not isinstance(en, str) or not isinstance(ne, str):
        continue
    if k.endswith(".en"):
        continue  # English twin of a bilingual notice line, English by design
    if k.startswith(PROTECTED):
        blocking.append(("B1", k, "protected wording has a machine draft"))
    pe, pn = placeholders(en), placeholders(ne)
    if pe[0] != pn[0]:
        blocking.append(("B2", k, "placeholders %s vs %s" % (pe[0], pn[0])))
    if len(pe[1]) != len(pn[1]):
        blocking.append(("B2", k, "HTML tags %d vs %d" % (len(pe[1]), len(pn[1]))))
    low = en.lower()
    for pat, bad, good in TERMS:
        if re.search(pat, low) and bad in ne and good not in ne:
            blocking.append(("B3", k, "%s drafted as %s; reviewer uses %s" % (pat, bad, good)))
    for pat, bad, good in CONSISTENT:
        if re.search(pat, low) and bad in ne:
            blocking.append(("B7", k, "%s drafted as %s; the system uses %s" % (pat, bad, good)))
    if len(en.split()) <= 4 and re.match(r"^(no|not|none|no one)\b", low) and "होइन" in ne:
        blocking.append(("B4", k, "short answer option uses होइन: %s" % ne))
    plain_en, plain_ne = strip_tags(en).strip(), strip_tags(ne).strip()
    if re.search(r"[.?!]$", plain_en) and not plain_en.endswith(("e.g.", "etc.", "…")) and len(plain_en.split()) >= 4:
        if not re.search(r"[।?!॥.]\s*[\"”’)]*$", plain_ne):
            blocking.append(("B5", k, "sentence without end punctuation: …%s" % plain_ne[-30:]))
    no_abbr = re.sub(r"(?<![\u0900-\u097F])(वि\.\s?सं|ई\.\s?सं|कि\.\s?मी|पृ|डा|नं|प्रा|मि|ई)\.", " ", plain_ne)  # Nepali abbreviations keep their dot
    if re.search(r"[\u0900-\u097F]\s*\.(?:\s|$|[\"”’)])", no_abbr):
        blocking.append(("B8", k, "Latin full stop in Nepali; use ।: …%s" % plain_ne[-30:]))
    if re.search(r"[\u0900-\u097F\)][।?]", plain_ne):
        advisory.append(("A3", k, "no space before । or ?: …%s" % plain_ne[-30:]))
    for w in latin_words(ne):
        if w not in ALLOWED and w.lower() not in TECH and not re.fullmatch(r"[A-Z]{1,3}|[A-Z]+-?\d*|v\d*|r\d+", w):
            blocking.append(("B6", k, "English word left in Nepali: %s" % w))
            break
    if "responder" in low:
        advisory.append(("A1", k, "responder term to be decided by approvers: %s" % ne[:60]))
    if "device" in low:
        advisory.append(("A1", k, "device term (उपकरण / फारम) to be decided: %s" % ne[:60]))
    if len(plain_en.split()) >= 11 and len(plain_ne) < 0.85 * len(plain_en):
        advisory.append(("A2", k, "long sentence drafted short (%d vs %d characters)" % (len(plain_ne), len(plain_en))))

print("Nepali lessons check · %d machine-drafted strings · %d blocking · %d advisory" % (len(SCOPE), len(blocking), len(advisory)))
by = {}
for r, k, m in blocking:
    by.setdefault(r, []).append((k, m))
for r in sorted(by):
    print("\n%s (%d)" % (r, len(by[r])))
    for k, m in by[r]:
        print("  %-28s %s" % (k, m))
if "--all" in sys.argv:
    for r, k, m in advisory:
        print("  %s %-28s %s" % (r, k, m))
sys.exit(1 if blocking else 0)
