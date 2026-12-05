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


def test_school_pfa_is_first_contact():
    # Owner decision 5 Dec 2026 (1a): PFA delivered at schools is a first contact point (MSP 3.2), not MSP 3.8;
    # the compilation pages place "School-based activities" like the confirmation cards do.
    for page in ("directory.html", "assets/overview.js"):
        t = (ROOT / page).read_text(encoding="utf-8").replace(" ", "")
        assert '"School-basedactivities":["FC"]' in t, page


if __name__ == "__main__":
    test_loaded_by_both_pages()
    test_reader_logic()
    test_rows_marked_confirmed()
    test_school_pfa_is_first_contact()
    print("ok")
