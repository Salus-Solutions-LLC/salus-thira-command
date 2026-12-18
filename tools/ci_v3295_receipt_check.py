"""Offline verification of the v3.295 preflight reader, without any Azure or database call."""
import json
from unittest.mock import patch

import v3295_observation_preflight as probe


def main():
    marker = 'salus_v3295_' + 'a'*32 + '='
    execution = probe.JOB + '-test123'
    workspace = '0'*36
    good = marker + '1,1,1,0,0'

    def read(response):
        with patch.object(probe, 'optional', return_value=json.dumps(response)) as query:
            counts = probe.read_receipt(execution, marker, workspace)
            args = query.call_args.args
            assert args[:3] == ('monitor', 'log-analytics', 'query')
            kql = args[args.index('--analytics-query')+1]
            assert execution in kql and marker in kql and 'take 2' in kql
            return counts

    assert read([]) is None
    assert read([{'Receipt': good}]) == dict(zip(probe.FIELDS, (True, True, True, False, False)))
    assert read({'tables':[{'columns':[{'name':'Receipt'}], 'rows':[[good]]}]})['assigned_reviewer_valid']
    for value in (good + ' ', good + '1', 'prefix' + good, marker + 'STOP:query', marker + '1,1,1,X,0',
                  'other' + good[5:], None):
        try:
            read([{'Receipt': value}])
        except ValueError:
            continue
        raise AssertionError('Malformed evidence accepted')
    for result in ([{'Receipt':good}]*2, [{'Receipt':good},{'Receipt':marker+'0,1,1,0,0'}],
                   {'error':'partial', 'value':[{'Receipt':good}]}):
        try:
            read(result)
        except ValueError:
            continue
        raise AssertionError('Ambiguous evidence accepted')

    with patch.object(probe, 'run', return_value=workspace), patch.object(
            probe, 'optional', side_effect=['','[]',json.dumps([{'Receipt':good}])]) as lookup, patch.object(
            probe.time, 'sleep'), patch.object(probe, 'execute_once') as start:
        assert probe.collect(execution, marker)['session_roles_known']
        assert lookup.call_count == 3 and start.call_count == 0

    with patch.object(probe, 'run', return_value=workspace), patch.object(
            probe.time, 'monotonic', side_effect=[0,481]):
        try:
            probe.collect(execution, marker)
        except ValueError as exc:
            assert str(exc) == 'No receipt'
        else:
            raise AssertionError('Missing evidence accepted')
    print('PASS structured evidence, delayed read, malformed, conflicting, partial and missing receipt checks.')


if __name__ == '__main__':
    main()
