"""Map the startup form to the existing delivery checker; no mutation or approval."""
import argparse
import json
from pathlib import Path
from assessment_delivery_window import check


def check_startup(record, now):
    clock=record.get('clock',{})
    release=record.get('release',{})
    delivery={
        'task_id':record.get('task_id'),
        'instruction_reference':record.get('instruction_reference'),
        'scope':record.get('decision_unit'),
        'analyst':record.get('analyst_role'),
        'capacity':record.get('capacity_evidence_reference'),
        'source_inventory_reference':record.get('source_inventory_reference'),
        'quality_record_reference':record.get('quality_record_reference'),
        'quality_state':record.get('quality_state'),
        'observed_acceptance_at':clock.get('accepted_at'),
        'original_acceptance_at':clock.get('original_acceptance_at'),
        'original_deadline_at':clock.get('original_deadline_at'),
        'timezone':clock.get('timezone'),
        'returned_at':clock.get('actual_return_at'),
        'return_evidence_reference':record.get('outputs',{}).get('delivery_verification_reference'),
        'material_gaps':record.get('material_gaps',[]),
        'qualification_pending':record.get('qualification_pending',True),
        'qualification_evidence_reference':record.get('qualification_evidence_reference'),
        'external_issue_authorized':release.get('permission_to_send')=='granted',
        'issue_authority_reference':release.get('issue_authority_reference')
    }
    result=check(delivery,now)
    result['startup_state']=record.get('startup_disposition',{}).get('state','not_started')
    result['reader_state']=record.get('holds',{}).get('reader','unverified')
    result['proof_limit']='Startup clock-record consistency only; not completed research, source qualification, artifact acceptance, permission to proceed or release.'
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('record',type=Path);p.add_argument('--now',required=True)
    a=p.parse_args();result=check_startup(json.loads(a.record.read_text(encoding='utf-8-sig')),a.now)
    print(json.dumps(result,indent=2));return 0 if result['record_valid'] else 2


if __name__=='__main__':raise SystemExit(main())
