"""Fail-closed RNA panel/metadata/pseudobulk validation; no legacy SCT cache needed.

These checks validate processed inputs against each other. Extraction from the
original RNA assay is a separate step, not proved by internal consistency alone.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config


def main():
    p1 = config.PAPER1
    df = pd.read_csv(p1 / 'raw_panel_counts.csv', low_memory=False)
    md = pd.read_csv(p1 / 'metadata_all_cells.csv', low_memory=False)
    pb = pd.read_csv(p1 / 'pseudobulk_hep_by_donor.csv', index_col=0)
    excluded = {'cell_id', 'donor', 'stage', 'lobe', 'annotation', 'E_raw', 'nCount_RNA_md'}
    genes = [c for c in df if c not in excluded]
    values = df[genes].to_numpy()
    hep = df[df.annotation == 'Hepatocytes']
    checks = []

    def check(label, result):
        passed = bool(result)
        checks.append(passed)
        print(f'[{len(checks):02d}] {"PASS" if passed else "FAIL"}: {label}', flush=True)

    check('panel values are finite non-negative integers',
          np.isfinite(values).all() and (values >= 0).all() and
          np.equal(values, np.round(values)).all())
    check('E_raw equals panel metadata nCount_RNA',
          np.array_equal(df.E_raw, df.nCount_RNA_md))
    check('library size spans the source raw RNA range',
          df.E_raw.min() < 1500 and df.E_raw.max() > 20000)
    aligned = md.set_index('cell_id').reindex(df.cell_id)
    check('unique cell IDs and exact cell/donor/annotation/library alignment',
          df.cell_id.is_unique and md.cell_id.is_unique and
          aligned['Patient.ID'].astype(str).tolist() == df.donor.astype(str).tolist() and
          aligned['cell.annotation'].tolist() == df.annotation.tolist() and
          np.array_equal(aligned.nCount_RNA, df.E_raw))
    burden = hep[genes].sum().sort_values(ascending=False)
    check('ALB is among the two highest-burden panel genes', 'ALB' in burden.index[:2])
    check('per-cell panel sum does not exceed the full RNA library',
          (df[genes].sum(axis=1) <= df.E_raw).all())
    check('source inventory: 99,809 nuclei, 69,426 hepatocytes, 47 donors',
          len(df) == 99809 and len(hep) == 69426 and df.donor.nunique() == 47)
    check('detection plausibility: ALB >80%, GLUL <50%',
          (hep.ALB > 0).mean() > .8 and (hep.GLUL > 0).mean() < .5)
    critical = ['GLUL','CYP3A4','CYP2E1','CYP1A2','ADH4','AKR1D1','SLCO1B3',
                'ASS1','CPS1','PCK1','HAL','ALDOB','ARG1','FOS','JUN','HSPA1A',
                'VEGFA','KRT19','EPCAM','SOX4','ALB','ACTB','GAPDH','B2M']
    check('all analysis-critical genes are present', set(critical).issubset(genes))
    grouped = hep.assign(donor=hep.donor.astype(str)).groupby('donor')[genes].sum().T
    check('donor pseudobulk agrees exactly with every shared RNA panel gene',
          set(genes).issubset(pb.index) and set(grouped.columns) == set(pb.columns) and
          np.array_equal(grouped.to_numpy(), pb.loc[genes, grouped.columns].to_numpy()))
    if not all(checks):
        raise SystemExit(f'RNA validation failed: {sum(checks)}/{len(checks)} checks passed')
    print(f'RNA processed-input validation passed: {len(checks)}/{len(checks)}')


if __name__ == '__main__':
    main()
