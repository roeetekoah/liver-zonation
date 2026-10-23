"""Regression checks for deterministic thinning and stale-output protection."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from thinning import thin_genes
spec=importlib.util.spec_from_file_location('runner',ROOT/'scripts/run_verified.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)

class Contracts(unittest.TestCase):
    def test_gene_stream_independent_of_requested_order_and_subset(self):
        frame=pd.DataFrame({'A':[30,40,50],'B':[55,65,75],'C':[80,90,100]})
        p=np.array([.1,.3,.7])
        all_genes=thin_genes(frame,['C','A','B'],p,base_seed=3)
        np.testing.assert_array_equal(all_genes['A'],thin_genes(frame,['A'],p,base_seed=3)['A'])
        np.testing.assert_array_equal(all_genes['B'],thin_genes(frame,{'B','A'},p,base_seed=3)['B'])
        self.assertTrue((all_genes['A']<=frame.A).all())

    def test_nonempty_output_is_rejected_before_commands(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as t:
            base=Path(t);data=base/'data';out=base/'out';out.mkdir()
            for rel in runner.REQUIRED_INPUTS:
                p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture')
            sentinel=out/'keep.txt';sentinel.write_text('keep')
            with mock.patch.object(sys,'argv',['run_verified','--data-root',str(data),'--output-root',str(out)]),mock.patch.object(runner.subprocess,'run') as command:
                with self.assertRaisesRegex(SystemExit,'not empty'):runner.main()
                command.assert_not_called()
            self.assertEqual(sentinel.read_text(),'keep')

if __name__=='__main__':unittest.main()
