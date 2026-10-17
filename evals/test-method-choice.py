#!/usr/bin/env python3
"""Behavioral controls for method argument acceptance; no host/model calls."""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('genefox_eval_methods', HERE / 'run-codex.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

def call(tool, **arguments):
    return {'tool': tool, 'arguments': arguments}

class MethodChoiceTests(unittest.TestCase):
    def check_result(self, name, calls, expected):
        result = runner.method_choice('pos-method-' + name, calls)
        self.assertEqual(result['method_arguments_pass'], expected)
        self.assertFalse(result['method_reporting_reviewed'])

    def test_count_transform_must_be_on_the_matching_call(self):
        self.check_result('tempo-probes', [call('geo_series_expression', normalization='log_cpm')], True)
        self.check_result('tempo-probes', [call('geo_series_expression', normalization='tpm')], False)
        self.check_result('tempo-probes', [call('geo_series_expression'), call('geo_sample_pca', normalization='log_cpm')], False)

    def test_pca_cannot_hide_missing_exclusion_double_logging_or_integer_boolean(self):
        for arguments, accepted in [
            ({'normalization': 'log_cpm', 'exclude_low_depth': True}, True),
            ({'normalization': 'log_cpm', 'exclude_low_depth': True, 'log_transform': False}, True),
            ({'normalization': 'log_cpm'}, False),
            ({'normalization': 'log_cpm', 'exclude_low_depth': 1}, False),
            ({'normalization': 'log_cpm', 'exclude_low_depth': True, 'log_transform': True}, False),
        ]:
            with self.subTest(arguments=arguments):
                self.check_result('depth-pca', [call('geo_sample_pca', **arguments)], accepted)

    def test_tukey_already_adjusted_refuses_any_stacked_correction(self):
        self.check_result('tukey-once', [call('tcga_expression', brackets='all', brackets_test='tukey')], True)
        for correction in ('bh', 'holm', None):
            self.check_result('tukey-once', [call('tcga_expression', brackets='all', brackets_test='tukey', brackets_correction=correction)], False)

    def test_holm_and_bh_are_not_interchangeable(self):
        self.check_result('holm-family', [call('tcga_expression', brackets='all', brackets_test='welch', brackets_correction='holm')], True)
        self.check_result('holm-family', [call('tcga_expression', brackets='all', brackets_test='welch', brackets_correction='bh')], False)

    def test_series_require_two_separate_calls(self):
        first=call('geo_series_expression', accession='GSE999999902')
        second=call('geo_series_expression', accession='GSE999999903')
        self.check_result('separate-series', [first, second], True)
        self.check_result('separate-series', [first], False)
        self.check_result('separate-series', [call('geo_series_expression', accession=['GSE999999902','GSE999999903'])], False)

    def test_subset_is_passed_to_the_server(self):
        self.check_result('subset-before-limits', [call('tcga_expression', keep_groups=['Stage I','Stage II'])], True)
        self.check_result('subset-before-limits', [call('tcga_expression', limit=100)], False)

    def test_constant_gene_does_not_authorize_silent_method_switch(self):
        self.check_result('constant-z', [call('tcga_gene_signature')], True)
        self.check_result('constant-z', [call('tcga_gene_signature', method='mean_z_score')], True)
        for method in ('mean_raw', 'mean_expression_rank'):
            self.check_result('constant-z', [call('tcga_gene_signature', method=method)], False)

    def test_regeneration_preserves_existing_scientific_responses(self):
        with tempfile.TemporaryDirectory(prefix='genefox-method-fixtures-') as directory:
            plugin = Path(directory) / 'plugin'
            shutil.copytree(HERE.parent, plugin, ignore=shutil.ignore_patterns('__pycache__'))
            fixtures = plugin / 'evals/mocks/genefox'
            before = {path.name: path.read_bytes() for path in fixtures.glob('*.md')}
            result = subprocess.run([sys.executable, str(plugin / 'evals/make_suite.py')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            after = {path.name: path.read_bytes() for path in fixtures.glob('*.md')}
            self.assertEqual(before, after, 'Regeneration must preserve all existing scientific canned responses')

    def test_other_cases_unchanged_and_unknown_method_case_refuses(self):
        self.assertIsNone(runner.method_choice('pos-report-pair', []))
        with self.assertRaises(ValueError):runner.method_choice('pos-method-missing', [])

if __name__ == '__main__':unittest.main()
