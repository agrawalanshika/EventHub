import json, re, sys
from pathlib import Path
from openapi_spec_validator import validate

docs = Path(__file__).resolve().parents[1] / "docs"
spec = json.loads((docs / "openapi.json").read_text())
validate(spec)
source = (docs / "ROADMAP.md").read_text(encoding="utf8").split(chr(96)*3+"text")[1]
headings = list(re.finditer(r"(?m)^(\d+)\. [^\n]+",source))
sections = {}
for h in headings:
    if int(h[1])==len(sections)+1:
        sections[int(h[1])] = h.start()
assert len(sections)==24
sec = {n:source[start:sections.get(n+1)] for n,start in sections.items()}
design = (docs/"DESIGN.md").read_text(encoding="utf8")
routes = re.findall(r"(GET|POST|PUT|DELETE) (/api/\S+)",sec[9])
assert len(set(routes))==17
for method,path in routes:
    op=spec["paths"][path][method.lower()]
    assert op["x-access"] and "200" in op["responses"]
pages=re.findall(r"●\s+(/\S+)",sec[14])
tools=re.findall(r"(\w+)\(\)",sec[10])
state=re.findall(r"── (\w+)",sec[10])
tables=re.findall(r"(?m)^(?:●\s+)?([a-z_]+)\b",sec[7])
assert [len(set(x)) for x in [pages,tools,state,tables]]==[10,9,7,10], tables
assert all(x in design for x in tools+state+tables)
assert sec[24].count("●")==11

rows=[]
def row(item,p,path=None,status=None):
    path=path or ["docs/ROADMAP.md","docs/DESIGN.md","backend/app","backend/app/agent","backend/app/tools","backend/app/rag","backend/app/agent","frontend","docs/TEST_PLAN.md"][p]
    evidence=["—","Design review","API and DB tests","Graph tests","§21 trace","Retrieval tests","§20 API","Playwright","Release regression"][p]
    rows.append(f"{n} | {item.replace('|','/')} | {p or '—'} | {path} | {evidence} | {status or ('Designed' if p==1 else 'Pending')}")
for n,body in sec.items():
    title,*lines=body.strip().splitlines()
    p=[0,1,8,2,2,1,1,2,2,2,3,3,5,6,7,7,8,1,1,8,8,4,0,0,8][n]
    row(title,1,"docs/ROADMAP.md","Reviewed")
    if n==7:
        for i,t in enumerate(tables):
            p=[2,2,2,2,3,3,3,5,5,2][i]
            row(t,p,"backend/app/models")
            fields=re.search(r"^\|"+t+r"\|([^|]+)",design,re.M)[1].split(".")[0]
            for field in ["id"]+fields.split(", ")+(["date","time"] if t=="events" else []):
                row(t+"."+field,p,"backend/app/models")
        continue
    if n==10:
        for t,p in zip(tools,[3,3,4,4,4,4,4,3,6]): row(t,p,"backend/app/tools")
        for f in state: row(f,3,"backend/app/agent/state.py")
        continue
    for line in lines:
        s=line.strip().lstrip("● ").strip()
        if not s or s.startswith(("↓",chr(96),"MVP   ","Layer   ","Role   ","User Request   ")): continue
        if n==22:
            core,opt=re.split(r"\s{2,}",s,1)
            row(core,[2,2,2,3,5,7,7][sum(r.endswith("Optional") for r in rows)])
            row(opt,0,status="Optional")
            continue
        if n==23:
            p={"Python":2,"LLM":3,"Multi-step Agents":4,"Embeddings":5,"Agent + RAG":6,"Frontend":7,"Testing":8}.get(s,p)
            row(s,p,{"Logging":"backend/app/observability","Testing":"backend/tests","Docker":"deployment","Deployment":"deployment","REST APIs":"docs/openapi.json"}.get(s),"Learning")
            continue
        if n==17 and s.startswith("Week"): p=int(s[5])
        if n==18 and s[0].isdigit(): p=[1,1,2,2,3,3,4,5,6,7,7,8][int(s.split(".")[0])-1]
        if n==3: p={"Agentic AI":3,"RAG & Knowledge":5,"Dashboard & Reporting":7,"Execute multi-step workflows":4}.get(s,p)
        if n==8: p=3 if "agent/" in s else 5 if "rag/" in s else 7 if "observability/" in s else 2 if "db/" in s else p
        if n==9:
            if "/api/" in s: row(s,3 if "/chat" in s else 2,"docs/openapi.json → backend/app/api")
            continue
        if n in (2,3,5,15,16,24) and "●" not in line: continue
        if n in (1,11): continue
        if n==4 and not s.startswith(("ADMIN","USER")): continue
        row(s,p,"frontend/app"+s.split()[0] if n==14 else None)
ledger=docs/"COVERAGE.md"
if "--init" in sys.argv:
    with ledger.open("x",encoding="utf8") as f:
        f.write("# Roadmap coverage\n\nPending paths and tests are planned. Design review covers scope only.\n\nSection | Item | Phase | Artifact | Evidence or planned check | Status\n---|---|---|---|---|---\n"+"\n".join(rows)+"\n")
saved=ledger.read_text(encoding="utf8")
assert all(x in saved for x in pages+tools+tables+state)
assert all(r.split(" | ")[1] in saved for r in rows)
print("OpenAPI valid.",sum(map(len,spec["paths"].values())),"operations. 24 sections, 17 required operations, 10 pages, 9 tools, 7 state fields, 10 tables.",len(rows),"coverage rows.")

