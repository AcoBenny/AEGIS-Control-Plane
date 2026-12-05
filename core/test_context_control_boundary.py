"""Isolated control.prepare boundary fixtures, not full ACE/AKG integration."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


class Boundary(unittest.TestCase):
    def setUp(self):
        self.calls = []
        calls = self.calls
        class Convergence:
            memory = object()
            def status(self, contract):
                return {'remaining_units': 2, 'mandatory': contract['requirements']}
        def require(ok, message):
            if not ok:
                raise ValueError(message)
        def prompt(contract, phase):
            return {'phase': phase, 'requirements': contract['requirements']}
        def build(*args, **kwargs):
            calls.append('build')
            return types.SimpleNamespace(recall=lambda **kw: {'nodes': []}), {'methods': []}
        modules = {name:types.ModuleType(name) for name in ('ppe','strategy','ace','akg')}
        for name, key, value in [('ppe','require',require),('strategy','prompt',prompt),('ace','Convergence',Convergence),('akg','build',build)]:
            setattr(modules[name],key,value)
        spec = importlib.util.spec_from_file_location('context_control_under_test',Path(__file__).with_name('control.py'))
        self.control = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,modules):
            spec.loader.exec_module(self.control)
        self.journal = Convergence()
        self.contract = {'owner_lock':'owner','requirements':[{'id':'R1','proof_kind':'download','mandatory':True}]}
    def run_prepare(self, **kw):
        return self.control.prepare(self.journal,self.contract,'execute',{'phase':'execute'},**kw)
    def test_existing_default_shape(self):
        result = self.run_prepare()
        self.assertNotIn('context_control', result)
        self.assertEqual(self.calls,['build'])
    def test_local_passive_no_deferral(self):
        result = self.run_prepare(context_observations={'host':'local'})
        self.assertEqual(result['recall_status'],'AVAILABLE')
        self.assertEqual(self.calls,['build'])
    def test_pressure_defers_optional_not_mandatory(self):
        for observation in [{'host':'web'}, {'host':'web','workload_bytes':10,'workload_limit':100,'upcoming_bytes':90}, {'host':'local','warning':True}]:
            result = self.run_prepare(context_observations=observation)
            self.assertEqual(result['recall_status'],'DEFERRED')
            self.assertIsNone(result['recall'])
            self.assertEqual(result['compiled_prompt']['requirements'],self.contract['requirements'])
            self.assertEqual(result['research_control']['remaining_units'],2)
            self.assertEqual(result['assurance'],'GUIDED_ONLY')
        self.assertEqual(self.calls,[])
    def test_invalid_observation_fails_before_recall(self):
        with self.assertRaises(ValueError):
            self.run_prepare(context_observations={'host':'web','used':3})
        self.assertEqual(self.calls,[])


if __name__=='__main__':
    unittest.main()
