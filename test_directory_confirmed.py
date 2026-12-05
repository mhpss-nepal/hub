"""Partner confirmation answers replace that organisation's compilation rows (owner decision, 5 Dec 2026).
Locks: the shared reader exists and is loaded by Overview and Directory; only places marked "running" count;
the latest answer per link wins; test links are skipped; a "first contact" role adds FC; places without
"palika, district" fall back to a named district or "Remote or national"; places typed in another order
(district first) still find their palika or district (QC 5 Dec 2026)."""
import json, pathlib, subprocess, textwrap

ROOT = pathlib.Path(__file__).resolve().parent


def test_loaded_by_both_pages():
    for page in ("overview.html", "directory.html"):
        assert '<script src="assets/directory-confirmed.js"></script>' in (ROOT / page).read_text(encoding="utf-8")


def test_reader_logic():
    js = textwrap.dedent(r"""
    global.window = {};
    function enc(x){ if(typeof x==="boolean")return{booleanValue:x}; if(typeof x==="string")return{stringValue:x};
      if(Array.isArray(x))return{arrayValue:{values:x.map(enc)}}; if(x&&typeof x==="object"){const f={};for(const k in x)f[k]=enc(x[k]);return{mapValue:{fields:f}}} return{nullValue:null}; }
    const doc=(col,id,o)=>({document:{name:"p/d/"+col+"/"+id,fields:enc(o).mapValue.fields}});
    const links=[doc("directory_validation","TOKA",{orgName:"Org A",open:true,test:false,rows:[{id:"R1",locations:[{id:"L1",label:"Bidur, Nuwakot"},{id:"L2",label:"Kalika, Rasuwa"},{id:"L3",label:"Remote (telephone)"}]}]}),
                 doc("directory_validation","TOKT",{orgName:"Test org",open:true,test:true,rows:[]}),
                 doc("directory_validation","TOKB",{orgName:"Org B",open:true,test:false,rows:[]})];
    const resp=[doc("directory_validation_responses","r0",{token:"TOKA",at:"2026-12-08T00:00:00Z",answers:{R1:{code:"24",role:"receives",places:{L1:{status:"running"}}}}}),
                doc("directory_validation_responses","r1",{token:"TOKA",at:"2026-12-09T00:00:00Z",answers:{R1:{code:"24",role:"first",places:{L1:{status:"running"},L2:{status:"stopped"},L3:{status:"running"}}}},added:[{code:"26",places:[{place:"OCMC Nuwakot Hospital",status:"running"},{place:"Nuwakot, Bidur Municipality, CMC field office",status:"running"},{place:"Sindhupalchok, Melamchi Municipality",status:"running"}]}]}),
                doc("directory_validation_responses","r2",{token:"TOKT",at:"2026-12-09T00:00:00Z",answers:{}})];
    window.BaselineAuth={token:async()=>"t"};
    global.fetch=async(u,o)=>({ok:true,json:async()=>JSON.parse(o.body).structuredQuery.from[0].collectionId==="directory_validation"?links:resp});
    window.CODES={DISTRICTS:[{name:"Nuwakot"},{name:"Rasuwa"},{name:"Sindhupalchok"}]};
    require(process.argv[1]);
    (async()=>{const DC=window.DirectoryConfirmed, r=await DC.load();
      const cands=[{code:"NP1",name:"Bidur Municipality",district:"Nuwakot"}];
      const pts=r.byOrg["Org A"].points.map(p=>Object.assign({},p,{res:DC.resolve(p,cands)}));
      console.log(JSON.stringify({links:r.links,answered:r.answered,orgs:Object.keys(r.byOrg),pts}));})();
    """)
    out = subprocess.run(["node", "-e", js, str(ROOT / "assets/directory-confirmed.js")], capture_output=True, text=True, check=True).stdout
    r = json.loads(out)
    assert r["links"] == 2 and r["answered"] == 1 and r["orgs"] == ["Org A"]
    by = {p["place"]: p for p in r["pts"]}
    assert set(by) == {"Bidur, Nuwakot", "Remote (telephone)", "OCMC Nuwakot Hospital", "Nuwakot, Bidur Municipality, CMC field office", "Sindhupalchok, Melamchi Municipality"}  # Kalika is stopped
    # QC 5 Dec 2026: places typed by partners in "district, palika, place" order still find their palika or district
    assert by["Nuwakot, Bidur Municipality, CMC field office"]["res"]["code"] == "NP1"
    assert by["Sindhupalchok, Melamchi Municipality"]["res"]["district"] == "Sindhupalchok"
    assert by["Bidur, Nuwakot"]["svc"] == ["24", "FC"] and by["Bidur, Nuwakot"]["res"]["code"] == "NP1"
    assert by["OCMC Nuwakot Hospital"]["res"] == {"district": "Nuwakot", "code": "", "name": ""}
    assert by["Remote (telephone)"]["res"]["district"] == "Remote or national"


def test_rows_marked_confirmed():
    d = (ROOT / "directory.html").read_text(encoding="utf-8")
    assert "${stc(p)}" in d and 'rdd.partConf' in d and 'id="confState"' in d
    o = (ROOT / "assets/overview.js").read_text(encoding="utf-8")
    assert "await confirmed();" in o and "confirmed: true" in o


def test_school_based_activities_are_msp_3_8():
    # Owner decision 5 Dec 2026, 22:50 (replaces 1a for the compilation): "School-based activities" in the EDCD and
    # CMC lists names a place, not PFA; the IASC MSP 4Ws appendix (2022) reads 4Ws 5.1 and 5.2 (psychosocial support
    # to education personnel and to classes or groups of children at schools) as MSP 3.8, so they stay on Tool 4
    # code 19 until the organisation corrects them on its confirmation card. PFA by School Health Nurses (Unity in
    # Health) remains a first contact point: their training was an orientation in basic psychosocial support (MSP 3.2).
    for page in ("directory.html", "assets/overview.js"):
        t = (ROOT / page).read_text(encoding="utf-8").replace(" ", "")
        assert '"School-basedactivities":["19"]' in t, page


def test_place_labels_after_the_data_were_completed():
    """5 Dec 2026: link labels with notes in brackets, other spellings and "not stated" places."""
    js = textwrap.dedent(r"""
    global.window = {}; global.fetch = null; require(process.argv[1]);
    const DC = window.DirectoryConfirmed;
    const C = [{code:"P1",name:"Belkotgadhi Municipality",district:"Nuwakot"},{code:"P2",name:"Tarakeshwor RM",district:"Nuwakot"},
               {code:"P3",name:"Tarakeshwor Municipality",district:"Kathmandu"},{code:"P4",name:"Siddhalek RM",district:"Dhading"},
               {code:"P5",name:"Bharatpur Metropolitan City",district:"Chitwan"},{code:"P6",name:"Ratnanagar",district:"Chitawan"}];
    const r = s => { const p = s.split(","); return DC.resolve({place:s, palikaName:(p[0]||"").trim(), district:(p[1]||"").trim()}, C); };
    console.log(JSON.stringify(["Belkotgadhi (sites to confirm), Nuwakot","Tarkeshwor, Nuwakot","Tarkeshwor","Siddhalek (from 5W)",
      "Ratnanagar, Chitwan","district level / not stated","district level / not stated, Nuwakot","Remote (telephone)","TCPSC Thecho"].map(r)));
    """)
    out = json.loads(subprocess.run(["node", "-e", js, str(ROOT / "assets/directory-confirmed.js")], capture_output=True, text=True, check=True).stdout)
    assert out[0]["code"] == "P1" and out[1]["code"] == "P2"
    assert out[2]["code"] == ""                       # two districts have a Tarakeshwor: not guessed
    assert out[3]["code"] == "P4"
    assert out[4]["code"] == "P6" and out[4]["district"] == "Chitwan"   # one spelling per district
    assert out[5]["district"] == "Place not stated" and out[6]["district"] == "Nuwakot"
    assert out[7]["district"] == "Remote or national" and out[8]["district"] == "Place to be checked"


if __name__ == "__main__":
    test_loaded_by_both_pages()
    test_reader_logic()
    test_rows_marked_confirmed()
    test_place_labels_after_the_data_were_completed()
    test_school_based_activities_are_msp_3_8()
    print("ok")
