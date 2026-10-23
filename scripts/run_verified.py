"""Run the bounded portfolio route, retaining a manifest even after a failed step."""
from __future__ import annotations
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_INPUTS = (
    'processed/paper1/raw_panel_counts.csv',
    'processed/paper1/metadata_all_cells.csv',
    'processed/paper1/pseudobulk_hep_by_donor.csv',
    'processed/paper1/donor_meta.csv',
)
STEPS = (
    ('01_raw_count_sanity', 'src/prep/06_sanity_raw.py'),
    ('02_batch_inventory', 'src/confound/batch_qc.py'),
    ('03_donor_metrics', 'src/census/load_bearing.py'),
    ('04_equivalence', 'src/confound/equivalence_bound.py'),
    ('05_detection_limits', 'src/confound/mde.py'),
    ('06_genomewide_trend', 'src/dge/dge_genomewide.py'),
    ('07_plan_a', 'src/dge/plan_a_genomewide.R'),
    ('08_camera', 'src/dge/geneset_camera.R'),
    ('09_geneset_controls', 'src/dge/geneset_verify.R'),
    ('10_within_pc_detox', 'src/dge/geneset_verify_test4.py'),
    ('11_detox_sensitivity', 'src/dge/geneset_sensitivity.R'),
)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def r_command(script, library=None):
    expression = ('a<-commandArgs(TRUE); if(nzchar(a[1])) .libPaths(c(a[1],.libPaths())); '
                  'source(a[2],chdir=FALSE)')
    return ['Rscript', '-e', expression, str(library or ''), str(script)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--output-root', type=Path, required=True,
                        help='New or empty directory; existing outputs are rejected.')
    parser.add_argument('--r-library', type=Path,
                        help='Optional R user-library directory, added before sourcing R scripts.')
    args = parser.parse_args()
    data_root = args.data_root.expanduser().resolve()
    output_root = args.output_root.expanduser().resolve()
    missing = [rel for rel in REQUIRED_INPUTS if not (data_root / rel).is_file()]
    if missing:
        raise SystemExit('Missing required processed inputs:\n  ' + '\n  '.join(missing))
    if output_root == data_root or data_root.is_relative_to(output_root) or output_root.is_relative_to(data_root):
        raise SystemExit('Keep the output directory separate from the input data tree.')
    if output_root.exists() and (not output_root.is_dir() or any(output_root.iterdir())):
        raise SystemExit(f'Output directory is not empty: {output_root}')
    output_root.mkdir(parents=True, exist_ok=True)
    log_dir = output_root / 'logs'
    log_dir.mkdir()
    env = os.environ.copy()
    env['LIVER_ZONATION_DATA_ROOT'] = str(data_root)
    env['LIVER_ZONATION_RESULTS_ROOT'] = str(output_root)
    env['PYTHONIOENCODING'] = 'utf-8'
    manifest = {
        'git_head': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'working_tree_dirty': bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)),
        'python': platform.python_version(),
        'python_packages': {p: importlib.metadata.version(p) for p in
                            ['numpy','pandas','scipy','statsmodels','matplotlib']},
        'inputs': {rel: sha256(data_root / rel) for rel in REQUIRED_INPUTS},
        'source_hashes': {str(p.relative_to(ROOT)).replace('\\','/'): sha256(p)
                          for parent in [ROOT/'src',ROOT/'scripts',ROOT/'data/signatures']
                          for p in sorted(parent.rglob('*'))
                          if p.is_file() and p.suffix in {'.py','.R','.txt','.sh'}},
        'steps': [], 'status': 'running',
    }
    def save_manifest():
        manifest['outputs'] = {p.relative_to(output_root).as_posix(): sha256(p)
                               for p in sorted(output_root.rglob('*'))
                               if p.is_file() and p.name != 'run-manifest.json'}
        (output_root/'run-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

    try:
        probe = 'cat(R.version.string,"\\n"); for(p in c("edgeR","limma")) {stopifnot(requireNamespace(p,quietly=TRUE)); cat(p,as.character(packageVersion(p)),"\\n")}; print(formals(limma:::camera.default)[c("inter.gene.cor","use.ranks")]); sessionInfo()'
        preflight = output_root / 'r-preflight.R'
        preflight.write_text(probe,encoding='utf-8')
        steps = [('00_r_environment',r_command(preflight,args.r_library))] + [
            (label, r_command(script,args.r_library) if script.endswith('.R') else [sys.executable,script])
            for label,script in STEPS]
        for label,command in steps:
            print(f'[{label}]',flush=True)
            run = subprocess.run(command,cwd=ROOT,env=env,text=True,encoding='utf-8',errors='replace',
                                 stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            (log_dir/f'{label}.log').write_text(run.stdout,encoding='utf-8')
            manifest['steps'].append({'step':label,'command':command,'exit_code':run.returncode})
            save_manifest()
            if run.returncode:
                raise RuntimeError(f'Step failed: {label}; see its log')
        manifest['status'] = 'complete'
    except Exception as error:
        manifest['status'] = 'failed'
        manifest['error'] = str(error)
        raise SystemExit(str(error)) from error
    finally:
        save_manifest()
    print(f'Verified route completed. Manifest: {output_root / "run-manifest.json"}')


if __name__ == '__main__':
    main()
