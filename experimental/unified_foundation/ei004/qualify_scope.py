"""Run current discovery separately from pinned historic fixtures, with exact accounted exclusions."""
import argparse, collections, hashlib, json, pathlib, sys, unittest


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scripts',type=pathlib.Path,required=True)
    p.add_argument('--manifest',type=pathlib.Path,required=True)
    args=p.parse_args();scripts=args.scripts.resolve();manifest_bytes=args.manifest.read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest()!='b12434aa40681fc04152bb1b756f5161ad09e79092d2f1814482b6d3a56b057b':
        raise SystemExit('HOLD exact historical scope manifest digest mismatch')
    manifest=json.loads(manifest_bytes)
    expected=manifest['historical_cases']
    if len(expected)!=manifest['historical_unique_ids'] or sum(x['occurrences'] for x in expected.values())!=manifest['historical_occurrences']:
        raise SystemExit('invalid scope inventory')
    for row in expected.values():
        path=scripts/(row['historical_test'].split('.')[0]+'.py')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row['test_source_sha256']:
            raise SystemExit('historical test source changed: '+path.name)
    sys.path.insert(0,str(scripts))
    all_tests=list(flatten(unittest.defaultTestLoader.discover(str(scripts),pattern='test_*.py')))
    actual=collections.Counter(t.id() for t in all_tests if t.id() in expected)
    required=collections.Counter({k:v['occurrences'] for k,v in expected.items()})
    if actual!=required:
        raise SystemExit('HOLD scope drift: '+str({'actual':dict(actual),'expected':dict(required)}))
    selected=[t for t in all_tests if t.id() not in expected]
    print(json.dumps({'discovered':len(all_tests),'current_selected':len(selected),'historical_not_run_in_current':sum(actual.values()),'unique_historical':len(actual),'excluded':dict(actual)},sort_keys=True),flush=True)
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(selected))
    print(json.dumps({'current_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skips':len(result.skipped),'unexpected_successes':len(result.unexpectedSuccesses),'expected_failures':len(result.expectedFailures),'historical_not_counted_as_current_pass':True},sort_keys=True),flush=True)
    return 0 if result.wasSuccessful() and not result.skipped and not result.expectedFailures and result.testsRun==len(selected) else 1

if __name__=='__main__':raise SystemExit(main())
