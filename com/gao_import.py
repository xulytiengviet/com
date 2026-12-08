"""Translate reviewed Gạo JSONL exports to Cơm input without inferring rights."""
import json,sys
def adapt(row):
    if row.get('lang')!='vie' or row.get('is_representative') is not True or row.get('contam_flags')!=[]: return None
    if row.get('pii_reviewed') is not True or not row.get('license_spdx') or not row.get('license_evidence') or not row.get('source_locator') or not row.get('source') or not row.get('group'): return None
    if row.get('consent') in ('denied','opt-out','withdrawn'):return None
    return dict(text=row['text'],source='gao:'+row['source']+':'+row['source_locator'],license=row['license_spdx'],evidence=row['license_evidence'],pii_reviewed=True,group=row['group'])
if __name__=='__main__':
    for line in sys.stdin:
        r=adapt(json.loads(line))
        if r is not None:print(json.dumps(r,ensure_ascii=False))
