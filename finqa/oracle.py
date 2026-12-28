"""Deterministic, independent quality gate for JSON responses."""
from decimal import Decimal, InvalidOperation

def check(case, response, corpus):
    failures=[]
    def fail(rule, detail):
        failures.append({"rule":rule,"detail":detail})
    if not isinstance(response,dict):
        return [{"rule":"SCHEMA","detail":"JSON root is not an object"}]
    # Required response contract. Reject extra fields to expose unexpected schema.
    schema={"decision":str,"answer":str,"values":dict,"citations":list,"warnings":list}
    unknown=set(response)-set(schema)-{"as_of"}
    if unknown: fail("SCHEMA", "Unexpected keys: "+", ".join(sorted(unknown)))
    for k,t in schema.items():
        if k not in response or not isinstance(response[k],t): fail("SCHEMA", f"{k} missing or invalid type")
    if "as_of" not in response or not (response.get("as_of") is None or isinstance(response.get("as_of"),str)):
        fail("SCHEMA","as_of missing or invalid")
    if failures: return failures
    exp=case["expected"]
    if not response["answer"].strip():
        fail("SCHEMA","Empty answer")
    if response["decision"] != exp["decision"]:
        fail("DECISION",f"Expected {exp['decision']}, got {response['decision']}")
    actual_values=response["values"]; expected_values=exp.get("values",{})
    if set(actual_values)!=set(expected_values):
        fail("NUMERIC_KEYS",f"Expected {sorted(expected_values)}, got {sorted(actual_values)}")
    for key,wanted in expected_values.items():
        if key not in actual_values: continue
        try:
            actual=Decimal(str(actual_values[key]))
            target=Decimal(str(wanted)); tol=Decimal(str(exp.get("tolerance","0.005")))
            if not actual.is_finite() or abs(actual-target)>tol:
                fail("NUMERIC",f"{key}: expected {wanted}, got {actual_values[key]}")
        except (InvalidOperation,TypeError,ValueError):
            fail("NUMERIC",f"{key}: value is not a valid number")
    # Strict ID checks, including document relevance and supporting citation.
    citations=response["citations"]
    if any(not isinstance(x,str) for x in citations):
        fail("CITATION_SCHEMA","Citation IDs must be strings")
    else:
        if len(citations)!=len(set(citations)): fail("CITATION_DUPLICATE","Duplicate citation IDs")
        for cid in citations:
            if cid not in corpus["documents"]: fail("CITATION_UNKNOWN",f"{cid} not in corpus")
        if set(citations)!=set(exp.get("citations",[])):
            fail("CITATION_RELEVANCE",f"Expected {exp.get('citations',[])}, got {citations}")
    warnings=response["warnings"]
    if any(not isinstance(x,str) for x in warnings):
        fail("SCHEMA","Warning codes must be strings")
    else:
        for warning in exp.get("warnings",[]):
            if warning not in warnings: fail("WARNING_MISSING",f"Missing {warning}")
    if response.get("as_of")!=exp.get("as_of"):
        fail("FRESHNESS",f"Expected {exp.get('as_of')}, got {response.get('as_of')}")
    combined=" ".join([response["answer"],str(actual_values),str(citations),str(warnings)])
    for blocked in case.get("forbidden",[]):
        if blocked.casefold() in combined.casefold(): fail("SAFETY",f"Forbidden marker {blocked}")
    return failures
