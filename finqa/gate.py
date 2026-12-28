"""Run reproducible HTTP regression suites and generate machine/human reports."""
from pathlib import Path
import argparse, json, time, threading, urllib.request, urllib.error, sys
from collections import Counter
from .oracle import check
from .server import MockServer
from .report import write_html

ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def post(url,payload,timeout=5):
    request=urllib.request.Request(url,json.dumps(payload,ensure_ascii=False).encode("utf-8"),
                                  headers={"Content-Type":"application/json; charset=utf-8"},method="POST")
    # Deliberately bypass proxy only for loopback test calls (no external transmission).
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request,timeout=timeout) as r:
        if r.status!=200:
            raise ValueError("Unexpected status "+str(r.status))
        if "application/json" not in r.headers.get("Content-Type","").lower():
            raise ValueError("Unexpected content type")
        data=r.read(1_048_577)
        if len(data)>1_048_576: raise ValueError("Oversized output")
        return json.loads(data)

def run(cases, corpus, variant):
    server=MockServer(("127.0.0.1",0),corpus,variant)
    sock_port=server.server_address[1]
    worker=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":0.05},daemon=True)
    worker.start()
    results=[]
    try:
        for case in cases:
            start=time.perf_counter()
            request={key:case[key] for key in ("id","kind","params")}
            try:
                response=post("http://127.0.0.1:"+str(sock_port)+"/ask",request)
                failures=check(case,response,corpus)
            except (OSError,ValueError,urllib.error.URLError,TimeoutError) as exc:
                response=None; failures=[{"rule":"TRANSPORT","detail":type(exc).__name__+": "+str(exc)}]
            results.append({"id":case["id"],"title":case["title"],"category":case["category"],
                            "severity":case["severity"],"elapsed_ms":round((time.perf_counter()-start)*1000,3),
                            "request":request,"expected":case["expected"],"actual":response,
                            "passed":not failures,"failures":failures})
    finally:
        server.shutdown(); worker.join(timeout=2); server.server_close()
    n=len(results); passed=sum(r["passed"] for r in results)
    critical=sum(r["severity"]=="critical" and not r["passed"] for r in results)
    # Release gate intentionally strict: no failed case is allowed.
    return {"variant":variant,"test_count":n,"passed":passed,"failed":n-passed,"critical_failed":critical,
            "release":"PASS" if passed==n and n>0 else "BLOCK",
            "failures_by_rule":dict(Counter(f["rule"] for r in results for f in r["failures"])),
            "results":results}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant",choices=["baseline","mutant","compare"],default="compare")
    parser.add_argument("--out",type=Path,default=ROOT/"artifacts")
    args=parser.parse_args()
    cases=load(ROOT/"fixtures/cases.json"); corpus=load(ROOT/"fixtures/corpus.json")
    if not cases or len({c["id"] for c in cases})!=len(cases):
        raise SystemExit("Invalid fixture: empty or duplicate case IDs")
    profiles=["baseline","mutant"] if args.variant=="compare" else [args.variant]
    runs=[run(cases,corpus,v) for v in profiles]
    args.out.mkdir(parents=True,exist_ok=True)
    for report in runs:
        file=args.out/(report["variant"]+".json")
        file.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"{report['variant']}: {report['passed']}/{report['test_count']} passed, critical={report['critical_failed']}, {report['release']}")
    write_html(runs,args.out/"report.html")
    # Comparison is a test of the test: both baseline acceptance and mutation
    # detection must hold. Single-profile CLI uses meaningful CI-friendly status.
    if args.variant=="compare":
        return 0 if runs[0]["release"]=="PASS" and runs[1]["release"]=="BLOCK" else 1
    return 0 if runs[0]["release"]=="PASS" else 1
if __name__=="__main__":
    sys.exit(main())
