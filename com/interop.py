"""Shared CQN features and finite-candidate teacher evidence; stdlib only."""
import argparse, hashlib, json, math, re
from .linguistic_core.core_contract import core_manifest,verify_core
from .linguistic_core.linguistic import analyze
SCHEMA="com.cqn/1"
TEACHER="com.teacher-candidates/1"
SPLITS=("train","validation","test")
PIECES=re.compile(r"\w+|[^\w]",re.UNICODE)
def sha(text):return hashlib.sha256(text.encode("utf8","strict")).hexdigest()
def file_sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b)
    return h.hexdigest()
def encode(text):
    if not isinstance(text,str) or len(text)>200000:raise ValueError("text budget")
    h=sha(text);spans=[]
    for m in PIECES.finditer(text):
        raw=m.group()
        if len(raw)<=8192:
            a=analyze(raw);ids=list(a.ids);status=a.status;cvn=a.cvn;cvss=a.cvss;provenance=a.provenance
        else:ids=[0]*4;status="literal";cvn=cvss=provenance=""
        spans.append(dict(text=raw,start=m.start(),end=m.end(),ids=ids,status=status,cvn=cvn,cvss=cvss,provenance=provenance))
    return dict(schema=SCHEMA,core=core_manifest(),raw=text,sha256=h,spans=spans)
def validate(obj):
    if not isinstance(obj,dict) or obj!=encode(obj.get("raw")):raise ValueError("CQN interchange mismatch")
    return True
def corpus_row(row):
    if row.get("split") not in SPLITS or sha(row["text"])!=row.get("id"):raise ValueError("source id/split")
    if not all(row.get(k) for k in ("doc_id","source","url","license","attribution")):raise ValueError("missing provenance")
    return {**row,"interop_schema":SCHEMA,"linguistic_mapping_sha256":core_manifest()["mapping_sha256"]}
def teacher_record(source,prompt,candidates,scores,checkpoint_sha256,ranker_sha256):
    r=corpus_row(source)
    if r["split"]!="train":raise ValueError("only train can be distilled")
    if not all(isinstance(s,str) and re.fullmatch("[0-9a-f]{64}",s) for s in (checkpoint_sha256,ranker_sha256)):raise ValueError("checkpoint digest")
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt)>8192:raise ValueError("prompt")
    sha(prompt)
    if not isinstance(candidates,list) or not 2<=len(candidates)<=128 or any(not isinstance(c,str) or not c.strip() or len(c)>8192 for c in candidates) or len(set(candidates))!=len(candidates):raise ValueError("candidates")
    for c in candidates:sha(c)
    if not isinstance(scores,list) or len(scores)!=len(candidates) or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e6 for x in scores):raise ValueError("scores")
    return dict(schema=TEACHER,core_mapping_sha256=core_manifest()["mapping_sha256"],source_id=r["id"],split="train",prompt=prompt,candidates=candidates,scores=scores,score_domain="finite-candidate-energy/higher-is-better",teacher="TinyKk",checkpoint_sha256=checkpoint_sha256,ranker_sha256=ranker_sha256,quality="silver-teacher-not-gold")
def validate_teacher(record,source):
    if record!=teacher_record(source,record["prompt"],record["candidates"],record["scores"],record["checkpoint_sha256"],record["ranker_sha256"]):raise ValueError("teacher record mismatch")
    return True
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True);s.add_parser("verify")
    a=s.add_parser("encode");a.add_argument("text")
    x=p.parse_args()
    print(json.dumps(verify_core() if x.cmd=="verify" else encode(x.text),ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
