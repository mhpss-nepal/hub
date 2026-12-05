/* =====================================================================
   MHPSS Nepal hub -- the home page (Coordination Hub), 5 Dec 2026
   Six cards by area of work, in the look of the Sadar Hati hub (owner
   decision 5 Dec 2026, previews "DNA Sadar Hati" v1/v2). Every card is
   visible to everyone; sorting by access happens after sign-in.
   English is authoritative. The Nepali lines are machine drafts, marked
   as such for the shared engine and queued for the Nepali reviewer.
   Loaded before assets/i18n.js.
   ===================================================================== */
(function () {
  "use strict";
  var S = window.I18N_STRINGS = window.I18N_STRINGS || {};
  var en = {
    "hh.mark": "MHPSS Nepal",
    "hh.h1": "Coordination Hub",
    "hh.lead": "One door to the forms and reports of the MHPSS response. Choose by what you need to do. Sign in once; it works on every internal page.",
    "hh.p.everyone": "Everyone",
    "hh.p.teams": "All teams",
    "hh.p.org": "Organisation · sign in",
    "hh.p.assign": "By assignment",
    "hh.p.coord": "Coordination team",
    "hh.p.account": "Your account",
    "hh.start.h": "Start here",
    "hh.start.p": "Register once with your organisation, role and work area. After that, sign in with the link sent to your work email.",
    "hh.start.in": "Sign in",
    "hh.start.reg": "Register",
    "hh.acc.h": "My account",
    "hh.acc.p": "Your profile, your language and signing out.",
    "hh.acc.entries": "My entries",
    "hh.acc.out": "Sign out",
    "hh.forms.h": "Field forms",
    "hh.forms.p": "Training & orientation and Grief Conversation. Open a form, copy its link or show its QR code.",
    "hh.forms.a": "Open field forms",
    "hh.rep.h": "Reporting",
    "hh.rep.p": "Training and orientation reports of your organisation.",
    "hh.rep.a": "Open reporting",
    "hh.serv.h": "Services & referral",
    "hh.serv.p": "Service Directory by palika, organisation and MSP activity, with confirmation links for partners and schools.",
    "hh.serv.a": "Open services",
    "hh.proj.h": "Projects",
    "hh.proj.p": "Work agreed with your organisation, such as grief conversations and the MSP rollout.",
    "hh.proj.a": "Open projects",
    "hh.desk.h": "Admin desk",
    "hh.desk.p": "Organisations, focal points and access. Visit statistics and the archive.",
    "hh.desk.a": "Open the desk",
    "hh.desk.lock": "Coordination team only",
    "hh.foot": "MHPSS Nepal · coordination of mental health and psychosocial support",
    "hh.dlg.h": "Sign in to open {name}",
    "hh.dlg.p": "{name} shows the work of your organisation, so we need to know who you are.",
    "hh.dlg.go": "Continue to sign in",
    "hh.dlg.reg": "First time? Register",
    "hh.dlg.after": "After you sign in, {name} opens straight away.",
    "hh.dlg.close": "Close"
  };
  var ne = {
    "hh.mark": "MHPSS नेपाल",
    "hh.h1": "समन्वय हब",
    "hh.lead": "MHPSS प्रतिकार्यका फारम र प्रतिवेदनहरूको एउटै ढोका। तपाईंले गर्नुपर्ने कामअनुसार छान्नुहोस्। एक पटक साइन इन गर्नुहोस्; यो सबै आन्तरिक पृष्ठमा चल्छ।",
    "hh.p.everyone": "सबैका लागि",
    "hh.p.teams": "सबै टोली",
    "hh.p.org": "संस्था · साइन इन",
    "hh.p.assign": "जिम्मेवारीअनुसार",
    "hh.p.coord": "समन्वय टोली",
    "hh.p.account": "तपाईंको खाता",
    "hh.start.h": "यहाँबाट सुरु गर्नुहोस्",
    "hh.start.p": "आफ्नो संस्था, भूमिका र कार्यक्षेत्रसहित एक पटक दर्ता गर्नुहोस्। त्यसपछि आफ्नो कार्यालयको इमेलमा पठाइएको लिङ्कबाट साइन इन गर्नुहोस्।",
    "hh.start.in": "साइन इन गर्नुहोस्",
    "hh.start.reg": "दर्ता गर्नुहोस्",
    "hh.acc.h": "मेरो खाता",
    "hh.acc.p": "तपाईंको प्रोफाइल, भाषा र साइन आउट।",
    "hh.acc.entries": "मेरा प्रविष्टिहरू",
    "hh.acc.out": "साइन आउट",
    "hh.forms.h": "फिल्ड फारम",
    "hh.forms.p": "तालिम तथा अभिमुखीकरण र शोक कुराकानी। फारम खोल्नुहोस्, यसको लिङ्क कपी गर्नुहोस् वा QR कोड देखाउनुहोस्।",
    "hh.forms.a": "फिल्ड फारम खोल्नुहोस्",
    "hh.rep.h": "प्रतिवेदन",
    "hh.rep.p": "तपाईंको संस्थाका तालिम तथा अभिमुखीकरण प्रतिवेदनहरू।",
    "hh.rep.a": "प्रतिवेदन खोल्नुहोस्",
    "hh.serv.h": "सेवा र प्रेषण",
    "hh.serv.p": "पालिका, संस्था र MSP गतिविधिअनुसार सेवा निर्देशिका, साझेदार र विद्यालयका लागि पुष्टि लिङ्कसहित।",
    "hh.serv.a": "सेवा खोल्नुहोस्",
    "hh.proj.h": "परियोजनाहरू",
    "hh.proj.p": "तपाईंको संस्थासँग सहमति भएका काम, जस्तै शोक कुराकानी र MSP विस्तार।",
    "hh.proj.a": "परियोजना खोल्नुहोस्",
    "hh.desk.h": "प्रशासन डेस्क",
    "hh.desk.p": "संस्था, फोकल पर्सन र पहुँच। भ्रमण तथ्याङ्क र अभिलेख।",
    "hh.desk.a": "डेस्क खोल्नुहोस्",
    "hh.desk.lock": "समन्वय टोलीका लागि मात्र",
    "hh.foot": "MHPSS नेपाल · मानसिक स्वास्थ्य तथा मनोसामाजिक सहयोगको समन्वय",
    "hh.dlg.h": "{name} खोल्न साइन इन गर्नुहोस्",
    "hh.dlg.p": "{name} मा तपाईंको संस्थाको काम देखिन्छ, त्यसैले तपाईं को हो भन्ने हामीलाई थाहा हुनुपर्छ।",
    "hh.dlg.go": "साइन इनमा जानुहोस्",
    "hh.dlg.reg": "पहिलो पटक? दर्ता गर्नुहोस्",
    "hh.dlg.after": "साइन इन गरेपछि {name} तुरुन्तै खुल्छ।",
    "hh.dlg.close": "बन्द गर्नुहोस्"
  };
  S.en = S.en || {}; S.ne = S.ne || {};
  Object.keys(en).forEach(function (k) { if (S.en[k] == null) S.en[k] = en[k]; });
  Object.keys(ne).forEach(function (k) { if (S.ne[k] == null) S.ne[k] = ne[k]; });
  var src = S._meta && S._meta.source;
  if (src && src.machine && src.machine.indexOf) Object.keys(ne).forEach(function (k) { if (src.machine.indexOf(k) < 0) { try { src.machine.push(k); } catch (e) { /* frozen */ } } });
})();
