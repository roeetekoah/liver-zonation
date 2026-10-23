"""Render committed donor evidence without the large raw input or R.

Run from any directory. Output must be new or empty. This renders saved results;
it does not re-extract RNA counts or rerun the statistical models.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
TABLES=ROOT/'results'/'tables'/'analysis'
INPUTS=['load_bearing_donor_table.csv','equivalence_bound.csv',
        'within_pc_detox_donors.csv','geneset_CYP_sensitivity.csv']


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-root',type=Path,required=True)
    args=p.parse_args(); out=args.output_root.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit('Output directory must be new or empty')
    data={name:pd.read_csv(TABLES/name) for name in INPUTS}
    out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,
                         'axes.spines.right':False,'figure.dpi':160})
    lb=data[INPUTS[0]].query("source == 'biopsy'")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2),layout='constrained')
    for ax,col,title,color in zip(axes,['PC_n','PP_n'],['PC-like','PP-like'],['#1D4ED8','#C0561B']):
        for stage,part in lb.groupby('F'):
            y=100*part[col]/part.N_thin
            jitter=np.linspace(-.13,.13,len(y))
            ax.scatter(stage+jitter,y,s=30,c=color,alpha=.6)
            ax.hlines(y.median(),stage-.25,stage+.25,color=color,linewidth=3)
        ax.set(title=title,xlabel='Biopsy fibrosis stage',ylabel='Retained nuclei (%)',xticks=range(5))
        ax.grid(axis='y',alpha=.2)
    fig.suptitle('Each point is a donor; bars show medians. Eight fixed thinning draws.')
    fig.savefig(out/'donor_metrics.png');plt.close(fig)
    d=data[INPUTS[2]].dropna(subset=['detox'])
    fig,ax=plt.subplots(figsize=(7,4.6),layout='constrained')
    for stage,part in d.groupby('F'):
        ax.scatter(stage+np.linspace(-.12,.12,len(part)),part.detox,c='#1B6E78',alpha=.65)
        ax.hlines(part.detox.mean(),stage-.24,stage+.24,color='#1B6E78',linewidth=3)
    ax.set(title='Five-gene burden in PC-like nuclei',xlabel='Biopsy fibrosis stage',
           ylabel='UMIs / nucleus at expected depth 1,500',xticks=range(5))
    fig.text(.5,.01,'37 eligible donors; donor means of usable draws. Relative RNA measure.',ha='center',fontsize=10)
    fig.savefig(out/'within_pc_burden.png',bbox_inches='tight');plt.close(fig)
    s=data[INPUTS[3]]
    labels={'all_F0_F4':'Full F0-F4','exclude_F0':'Exclude F0','run_adjusted':'Adjust for run',
            'omit_12':'Omit F4 donor 12','omit_22':'Omit F4 donor 22',
            'omit_68':'Omit F4 donor 68','omit_75':'Omit F4 donor 75'}
    s=s[s.scenario.isin(labels)&(s.test=='mROAST_TMM')].copy()
    fig,ax=plt.subplots(figsize=(8,4.5),layout='constrained')
    x=np.arange(len(s)); vals=s.FDR.to_numpy()
    ax.barh(x,vals,color=np.where(vals<.05,'#1B6E78','#B0413C'))
    ax.set_yticks(x,[labels[v] for v in s.scenario]);ax.invert_yaxis()
    ax.axvline(.05,color='black',ls='--',lw=1)
    for y,v in zip(x,vals):ax.text(v+.002,y,f'{v:.3f}',va='center',fontsize=10)
    ax.set(xlim=(0,.145),xlabel='CYP mROAST FDR (ten-set family within each scenario)',
           title='Self-contained CYP support depends on cohort definition')
    fig.savefig(out/'detox_sensitivity.png');plt.close(fig)
    manifest={'route':'saved-results rendering only','inputs':{
        name:hashlib.sha256((TABLES/name).read_bytes()).hexdigest() for name in INPUTS},
        'outputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('*.png')}}
    (out/'render-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(f'Rendered three saved-result figures to {out}')


if __name__=='__main__':main()
