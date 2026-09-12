"""Local integrity checks; no network, GPU, or scientific-performance claims."""
import importlib.util
import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdFingerprintGenerator
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


md = load("md_run", "src/md/colab_md.py")
summary = load("md_summary", "src/md/summarize_md_logs.py")
scoring = load("scoring", "src/scoring/score_molecules.py")
campaign = load("campaign", "src/md/colab_md_campaign_driver.py")

BLOCK = """===MD_RESULT_BEGIN===
run_kind=pilot
protocol_version=2 report_interval_ps=10 timestep_fs=4
production_steps=1250000
ns=5.0 frames=500 lig_heavy_atoms=3 seed=1101
ligand_RMSD_to_docked_A mean=1.2 max=2.0 final=1.0
ligand_RMSD_production_A mean=0.8 max=1.0 final=0.9
pocket_min_distance_A mean=3.0 max=4.0 final=3.0
pocket_contacts_4p5A mean=12.0 min=3 final=10
smiles=CCO
===MD_RESULT_END===
"""


class MDIntegrity(unittest.TestCase):
    def test_reject_existing_work_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                md.create_work_dir(Path(tmp))
            self.assertTrue(md.create_work_dir(Path(tmp) / "new").is_dir())

    def test_failed_docking_cannot_reuse_pose(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "lig_docked.sdf").write_text("stale")
            with patch.object(md.subprocess, "run") as run:
                with self.assertRaises(FileExistsError):
                    md.dock_ligand(work, 1)
                run.assert_not_called()
            (work / "lig_docked.sdf").unlink()
            failed = subprocess.CompletedProcess([], 7, "", "docking failed")
            with patch.object(md.subprocess, "run", return_value=failed):
                with self.assertRaises(subprocess.CalledProcessError):
                    md.dock_ligand(work, 1)
            success = subprocess.CompletedProcess([], 0, "", "")
            with patch.object(md.subprocess, "run", return_value=success):
                with self.assertRaises(RuntimeError):
                    md.dock_ligand(work, 1)

    def test_summary_excludes_ambiguous_smoke_and_nonfinite_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "run.log"
            log.write_text(BLOCK)
            self.assertEqual(summary.parse_log(log)["seed"], 1101)
            for invalid in (BLOCK + BLOCK, BLOCK.replace("pilot", "smoke"),
                            BLOCK.replace("mean=1.2", "mean=nan"),
                            BLOCK.replace("mean=1.2", "mean=broken"),
                            BLOCK.replace("===MD_RESULT_END===", "")):
                log.write_text(invalid)
                self.assertIsNone(summary.parse_log(log))

    def test_campaign_retries_preserve_prior_files(self):
        def fake_run(command, **kwargs):
            work = Path(command[command.index("--work-dir") + 1])
            work.mkdir()
            (work / "traj.dcd").write_bytes(b"test trajectory")
            seed = command[command.index("--work-dir") - 1]
            block = BLOCK.replace("seed=1101", f"seed={seed}")
            return subprocess.CompletedProcess(command, 0, block, "")

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(campaign, "OUT", Path(tmp)), patch.object(
                    campaign.subprocess, "run", side_effect=fake_run), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(campaign.main(), 0)
                self.assertEqual(campaign.main(), 0)
            self.assertEqual(len(list(Path(tmp).rglob("traj.dcd"))), 6)
            self.assertEqual(len(list(Path(tmp).rglob("*.log"))), 6)

    def test_invalid_duration_or_seed_rejected_before_execution(self):
        for args in (["CCO", "nan"], ["CCO", "0.001"], ["CCO", "1", "0"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                md.parse_args(args)


class ModelIntegrity(unittest.TestCase):
    def test_model_domains_are_distinct_and_persisted(self):
        fp = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
        refs = ["CCO", "c1ccccc1"]
        x = np.array([fp.GetFingerprint(Chem.MolFromSmiles(s)) for s in refs])
        clf = RandomForestClassifier(n_estimators=2, random_state=42).fit(x, [0, 1])
        reg = RandomForestRegressor(n_estimators=2, random_state=42).fit(x, [4, 6])
        common = {"schema_version": 1, "training_id": "test", "source_sha256": "test"}
        clf.lumen_metadata_ = {**common, "reference_smiles": refs}
        reg.lumen_metadata_ = {**common, "reference_smiles": [refs[1]], "known_smiles": refs}
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            joblib.dump(clf, directory / "fkbp12_rf_classifier.joblib")
            dest = directory / "fkbp12_rf_regressor.joblib"
            joblib.dump(reg, dest)
            scorer = scoring.FKBP12Scorer(directory)
            result = scorer.score([refs[0], refs[1], None, "", "invalid"])
            self.assertEqual(result.iloc[0].ad_tanimoto, 1.0)
            self.assertEqual(result.iloc[0].binder_ad_tanimoto, 1.0)
            self.assertFalse(result.iloc[0].in_domain)
            self.assertTrue(result.iloc[1].in_domain)
            self.assertFalse(result.iloc[2:].valid.any())
            self.assertFalse(result.iloc[2:].in_domain.any())
            self.assertEqual(list(scorer.score([]).columns), list(result.columns))
            reg.lumen_metadata_["training_id"] = "different"
            joblib.dump(reg, dest)
            with self.assertRaises(ValueError):
                scoring.FKBP12Scorer(directory)
            del reg.lumen_metadata_
            joblib.dump(reg, dest)
            with self.assertRaises(ValueError):
                scoring.FKBP12Scorer(directory)


if __name__ == "__main__":
    unittest.main()
