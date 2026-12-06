# SPDX-License-Identifier: AGPL-3.0-only
"""Development-only bounded candidate experiment; no product engine changes."""
import argparse, json, os, sys, tempfile, time
from pathlib import Path
from compression_baseline import ROOT, corpus, command, sha, structure, normalized_text, render, compare
DPI=(300,200,150,96,72)
TARGETS=(1000000,100000)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():parser.error('Output exists')
    rows=[]
    def invoke(q):
        return json.loads(command([sys.executable,'-I',ROOT/'engine'/'pdf_engine.py'],input=json.dumps(q).encode('utf-8')).stdout)
    with tempfile.TemporaryDirectory(prefix='pdfminimal-adaptive-') as td:
        root=Path(td)
        for src in corpus(root/'corpus'):
            before=src.stat().st_size
            wanted=[t for t in TARGETS if before>t]
            if not wanted:continue
            digest=sha(src); geometry=structure(src); text=normalized_text(src)
            reference=render(src,root/(src.stem+'-original'))
            def evaluate(name,options):
                dst=root/(src.stem+'-'+name+'.pdf')
                start=time.perf_counter()
                r=invoke({'op':'compress','paths':[str(src)],'destination':str(dst),**options})
                elapsed=time.perf_counter()-start
                if not r.get('ok'):return {'name':name,'valid':False,'seconds':elapsed}
                effective=dst if r['saved'] else src
                size=effective.stat().st_size
                check=compare(reference,render(effective,root/(src.stem+'-'+name+'-render')) if r['saved'] else reference)
                valid=bool(check['same_dimensions'] and size<=before and structure(effective)==geometry and normalized_text(effective)==text and sha(src)==digest and dst.exists()==r['saved'])
                return {'name':name,'valid':valid,'bytes':size,'worst_page_similarity':check['worst_page_similarity'],'mean_pixel_similarity':check['mean_pixel_similarity'],'seconds':round(elapsed,4)}
            candidates=[evaluate('dpi-'+str(dpi),{'custom':{'dpi':dpi,'grayscale':False}}) for dpi in DPI]
            for target in wanted:
                baseline=evaluate('baseline-'+str(target),{'target_bytes':target})
                pool=[c for c in [baseline,*candidates] if c['valid'] and c['bytes']<=target]
                # Choose the best measured worst-page fidelity among feasible candidates.
                # This is an offline oracle using independent rendering, not a shipping algorithm.
                choice=max(pool,key=lambda c:(c['worst_page_similarity'],c['mean_pixel_similarity'],-c['bytes'])) if pool else None
                row={'document':src.name,'input_sha256':digest,'input_bytes':before,'target_bytes':target,'baseline':baseline,'candidates':candidates,'best_feasible':choice,'baseline_met':bool(baseline['valid'] and baseline['bytes']<=target),'experiment_met':choice is not None}
                rows.append(row);print('ADAPTIVE_CASE '+json.dumps(row),flush=True)
    summary={'cases':len(rows),'baseline_met':sum(r['baseline_met'] for r in rows),'experiment_met':sum(r['experiment_met'] for r in rows),'higher_similarity_at_met_target':sum(bool(r['baseline_met'] and r['best_feasible'] and r['best_feasible']['worst_page_similarity']>r['baseline']['worst_page_similarity']) for r in rows),'validity_failures':sum(not c['valid'] for r in rows for c in [r['baseline'],*r['candidates']])}
    with args.output.open('x',encoding='utf-8') as f:json.dump({'scope':'synthetic oracle; same engine, not shipped','rows':rows,'summary':summary},f,indent=2)
    print('ADAPTIVE_SUMMARY '+json.dumps(summary),flush=True)
if __name__=='__main__':main()
