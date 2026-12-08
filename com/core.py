"""Cơm schema 1: immutable snapshots, exact originals, learned count model."""
import argparse, collections, hashlib, json, os, pathlib, re, sqlite3, subprocess, unicodedata
ROOT=pathlib.Path(__file__).resolve().parent.parent
SCHEMA='com.core/1'; ALPHABET='abcdefghijklmnopqrstuvwxyz '
LICENSES={'CC0-1.0','CC-BY-4.0','MIT','Apache-2.0','public-domain'}
def digest(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
def normalize(s): return ' '.join(unicodedata.normalize('NFC',s).split())
def bare(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('đ','d')) if unicodedata.category(c)!='Mn')
def tokens(s): return re.findall(r'[^\W\d_]+',s.lower(),re.UNICODE)
def trits(i):
    if type(i) is not int or not 0<=i<27: raise ValueError('symbol id')
    return [i//9-1,i//3%3-1,i%3-1]
def symbol(t):
    if len(t)!=3 or any(type(x) is not int or x not in (-1,0,1) for x in t): raise ValueError('trits')
    return 13+9*t[0]+3*t[1]+t[2]
def ring(i,p):
    if type(i) is not int or not 0<=i<27: raise ValueError('symbol id')
    return (i+p)%27
def encode(s): return [i for ch in s for i in ([ALPHABET.index(ch)] if ch in ALPHABET else [b+27 for b in ch.encode('utf8')])]
def decode(ids):
    out=bytearray()
    for i in ids:
        if type(i) is not int or not 0<=i<283: raise ValueError('id')
        out.extend(ALPHABET[i].encode() if i<27 else bytes([i-27]))
    return out.decode('utf8','strict')
def convert_many(texts, converter):
    env=dict(os.environ,CVNSS_CONVERTER=str(pathlib.Path(converter).resolve()))
    p=subprocess.run(['node',str(ROOT/'com/bridge.cjs')],input=''.join(json.dumps(t,ensure_ascii=False)+'\n' for t in texts),text=True,encoding='utf8',capture_output=True,env=env,check=True)
    rows=[json.loads(x) for x in p.stdout.splitlines()]
    if len(rows)!=len(texts) or any('error' in x for x in rows): raise ValueError('conversion failed')
    return rows
DDL='''CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE documents(id TEXT PRIMARY KEY,original TEXT NOT NULL,nfc TEXT NOT NULL,cvn TEXT NOT NULL,cvss TEXT NOT NULL,canonical TEXT NOT NULL,exact INTEGER NOT NULL,ambiguity TEXT NOT NULL,ids TEXT NOT NULL,source TEXT NOT NULL,license TEXT NOT NULL,evidence TEXT NOT NULL,split TEXT NOT NULL,grade TEXT NOT NULL);
CREATE TABLE unigram(word TEXT PRIMARY KEY,n INTEGER NOT NULL);
CREATE TABLE bigram(prev TEXT,word TEXT,n INTEGER NOT NULL,PRIMARY KEY(prev,word));
CREATE TABLE lexicon(bare TEXT,word TEXT,n INTEGER NOT NULL,PRIMARY KEY(bare,word));'''
def build(source,output,converter):
    output=pathlib.Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists(): raise FileExistsError(output)
    tmp=output.with_suffix(output.suffix+'.tmp'); rejects=collections.Counter(); seen=set(); un=collections.Counter(); bi=collections.Counter(); lex=collections.Counter(); splits=collections.Counter(); exact=0; total=0
    if tmp.exists(): raise FileExistsError(tmp)
    db=sqlite3.connect(tmp)
    try:
        db.executescript(DDL)
        batch=[]
        def flush():
            nonlocal exact,total
            if not batch:return
            cv=convert_many([x[2] for x in batch],converter)
            for (r,h,n,split),v in zip(batch,cv):
                ids=encode(v['cvss']); assert decode(ids)==v['cvss']; exact+=v['exact']; total+=1; splits[split]+=1
                db.execute('INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(h,r['text'],n,v['cvn'],v['cvss'],v['canonical'],v['exact'],json.dumps(v['ambiguity'],ensure_ascii=False),json.dumps(ids),r['source'],r['license'],r['evidence'],split,'silver'))
                if split=='train':
                    w=tokens(n); un.update(w); bi.update(zip(['<s>']+w,w+['</s>'])); lex.update((bare(x),x) for x in w)
            batch.clear()
        with open(source,encoding='utf8') as f:
            for line in f:
                try:
                    r=json.loads(line); text=r['text']; n=normalize(text); h=digest(n); license=r['license']; source_id=r['source']; evidence=r['evidence']; group=r.get('group',h)
                    if not all(isinstance(x,str) and x.strip() for x in (text,source_id,evidence,group)) or license not in LICENSES or r.get('pii_reviewed') is not True: raise ValueError('rights_or_review')
                    if len(n)<3 or len(n)>100000 or not tokens(n): raise ValueError('length')
                    if re.search(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:\+?84|0)[\d .-]{8,14}\d',n): raise ValueError('possible_pii')
                    if h in seen: rejects['duplicate']+=1; continue
                    seen.add(h); k=int(digest(group)[:8],16)%100; split='train' if k<80 else 'dev' if k<90 else 'test'; batch.append((r,h,n,split))
                except (ValueError,KeyError,TypeError,AttributeError): rejects['invalid_or_quarantined']+=1; continue
                if len(batch)>=256: flush()
        flush()
        if not un: raise ValueError('no training observations')
        db.executemany('INSERT INTO unigram VALUES (?,?)',sorted(un.items()))
        db.executemany('INSERT INTO bigram VALUES (?,?,?)',[(a,b,n) for (a,b),n in sorted(bi.items())]); db.executemany('INSERT INTO lexicon VALUES (?,?,?)',[(a,b,n) for (a,b),n in sorted(lex.items())])
        manifest={'schema':SCHEMA,'grade':'silver','model':'count-bigram/1','converter_sha256':hashlib.sha256(pathlib.Path(converter).read_bytes()).hexdigest(),'documents':total,'splits':dict(splits),'train_syllables':sum(un.values()),'vocabulary':len(un),'canonical_roundtrip_exact':exact,'rejects':dict(rejects),'input_sha256':hashlib.sha256(pathlib.Path(source).read_bytes()).hexdigest(),'ring':'mod27-feature/1','symbol_codec':'com.cvss-bytes/1'}
        db.execute('INSERT INTO meta VALUES (?,?)',('manifest',json.dumps(manifest,sort_keys=True))); db.commit(); assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'; db.close(); os.replace(tmp,output); return manifest
    except BaseException:
        db.close(); tmp.unlink(missing_ok=True); raise
class Core:
    def __init__(self,path):
        self.db=sqlite3.connect(pathlib.Path(path).resolve().as_uri()+'?mode=ro',uri=True); self.manifest=json.loads(self.db.execute("SELECT value FROM meta WHERE key='manifest'").fetchone()[0])
        if self.manifest['schema']!=SCHEMA: raise ValueError('unsupported schema')
    def close(self):self.db.close()
    def restore(self,text): return self.db.execute('SELECT word,n FROM lexicon WHERE bare=? ORDER BY n DESC,word LIMIT 20',(bare(text),)).fetchall()
    def predict(self,previous): return self.db.execute('SELECT word,n FROM bigram WHERE prev=? ORDER BY n DESC,word LIMIT 20',(previous.lower(),)).fetchall()
    def lookup(self,text): return self.db.execute('SELECT original,cvss,canonical,exact FROM documents WHERE id=?',(digest(normalize(text)),)).fetchone()
    def export(self,split):
        if split not in ('train','dev','test'): raise ValueError('split')
        for row in self.db.execute('SELECT id,nfc,cvss,ids,source,license FROM documents WHERE split=? ORDER BY id',(split,)):
            yield dict(zip(('id','text','cvss','ids','source','license'),row))|{'ids':json.loads(row[3])}
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True); b=sub.add_parser('build'); b.add_argument('source'); b.add_argument('db'); b.add_argument('--converter',default=str(ROOT/'private/converter.js'))
    for cmd in ('info','restore','predict','lookup','export'):
        q=sub.add_parser(cmd); q.add_argument('db');
        if cmd!='info':q.add_argument('value')
    a=p.parse_args()
    if a.cmd=='build': print(json.dumps(build(a.source,a.db,a.converter),ensure_ascii=False,indent=2));return
    c=Core(a.db)
    try:
        if a.cmd=='export':
            for r in c.export(a.value):print(json.dumps(r,ensure_ascii=False))
        else: print(json.dumps(c.manifest if a.cmd=='info' else getattr(c,a.cmd)(a.value),ensure_ascii=False,indent=2))
    finally:c.close()
if __name__=='__main__':main()
