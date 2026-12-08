"""Export only verified local Vcorplus shards, preserving upstream split/provenance."""
import argparse,gzip,hashlib,json,os,pathlib,re,tempfile
from .interop import corpus_row,file_sha,verify_core,SPLITS
COMMIT="3396ce719fcc26e56eb238523d07c8bd0659d2ce"
MANIFEST_SHA="50a66f01521b5384aae5275b1fb32f87d9b7ea3fd5278d2df4f0a38a2d9a0bf5"
def export(root,split,out,max_shards=0):
    if split not in SPLITS or max_shards<0:raise ValueError("split/budget")
    verify_core();root=pathlib.Path(root).resolve();out=pathlib.Path(out);manifest=root/"manifest.json"
    if file_sha(manifest)!=MANIFEST_SHA:raise ValueError("manifest mismatch")
    items=[e for e in json.loads(manifest.read_text(encoding="utf8"))["files"] if e["path"].startswith(split+"/")]
    if max_shards:items=items[:max_shards]
    if out.exists() or not items:raise ValueError("output exists or empty split")
    count=0;tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=out.parent,delete=False,mode="w",encoding="utf8",newline="\n") as f:
            tmp=pathlib.Path(f.name)
            for e in items:
                rel=e["path"]
                if not re.fullmatch(r"(train|validation|test)/part-\d{5}\.jsonl\.gz",rel):raise ValueError("shard path")
                p=(root/rel).resolve()
                if not p.is_relative_to(root) or p.stat().st_size!=e["bytes"] or file_sha(p)!=e["sha256"]:raise ValueError("shard integrity")
                h=hashlib.sha256();n=w=0
                with gzip.open(p,"rb") as gz:
                    for line in gz:
                        h.update(line);r=corpus_row(json.loads(line))
                        if r["split"]!=split:raise ValueError("split mismatch")
                        n+=1;w+=r["words"]
                        r.update(dataset_commit=COMMIT,dataset_manifest_sha256=MANIFEST_SHA)
                        f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+"\n")
                if (h.hexdigest(),n,w)!=(e["jsonl_sha256"],e["rows"],e["words"]):raise ValueError("shard content mismatch")
                count+=n
        os.link(tmp,out)
    finally:
        if tmp is not None:tmp.unlink(missing_ok=True)
    return dict(split=split,records=count,sha256=file_sha(out),dataset_manifest_sha256=MANIFEST_SHA,limited=bool(max_shards))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");p.add_argument("split",choices=SPLITS);p.add_argument("out");p.add_argument("--max-shards",type=int,default=0);a=p.parse_args()
    print(json.dumps(export(a.root,a.split,a.out,a.max_shards)))
