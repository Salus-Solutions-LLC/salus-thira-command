"""Prioritize existing prevention checks. No corpus reads, external actions or policy changes."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

# Keep IDs for the approved standard rather than copying an engagement or its lessons.
# A priority changes order only. No stage, approval, review or safeguard can be removed.
CONTROLS = {
    'startup': ('L01', 'Confirm purpose, authority, audience, holds and original 24-hour clock.'),
    'sources': ('L02–L08', 'Check access, originals, coverage, rights, contrary evidence and qualification.'),
    'analysis': ('L09–L14', 'Test assumptions and alternatives. Separate instructions, observations and outcomes.'),
    'operations': ('L10–L13', 'Trace the action, handoff, owner, costs, constraints and proof of effect.'),
    'planning': ('L11–L14', 'Check resource conflicts, alternatives, dependencies and recovery options.'),
    'training': ('L09, L12', 'Distinguish instructions and attendance from observed performance.'),
    'reporting': ('L15–L16', 'Reconcile findings and worksheet. Show changes to the source documents.'),
    'review': ('L20', 'Retain eight substantive checks and a separate terminal editorial review.'),
    'format': ('L17–L19', 'Check every final page, hidden review text, tables, links and fillable controls.'),
    'approval': ('L21–L23', 'Check protected holds and exact human authority for each consequential decision.'),
    'delivery': ('L24', 'Verify the exact attachment. Stop failed retries. Email needs separate authority.'),
    'follow_up': ('L25', 'Record outcomes and contrary feedback. Reopen affected work and verify the correction.'),
}
CACHE_VERSION = 'salus-prevention-order-v1'
FUNCTION_ID = re.compile(r'^[a-z][a-z0-9_]{0,63}$')

# Follow up on an observed issue without recirculating the original incident.
RETEST = {
    'startup': 'Resume the work from its handoff. Confirm the original deadline and holds survived.',
    'sources': 'Trace a material claim to its original version and look for a superseding source.',
    'analysis': 'Test the strongest competing explanation. Record whether the decision changes.',
    'operations': 'Trace one handoff through acknowledgement, action and proof of completion.',
    'planning': 'Test the fallback when two actions require the same limited resource.',
    'training': 'Check what participants could do without prompting and what remains unobserved.',
    'reporting': 'Trace one decision through the evidence, options, limitations and final summary.',
    'review': 'Verify changed content received the affected reviews and final editorial check.',
    'format': 'Open the final edition. Inspect changed pages and test applicable links and fields.',
    'approval': 'Compare the action and exact target with the current authority and any later hold.',
    'delivery': 'Compare the actual file bytes and record separately what the recipient confirmed.',
    'follow_up': 'Compare the next outcome with the prior issue and record any competing cause.',
}


def stage_for(code):
    """Discard error suffixes. Only fixed, known stage names can influence priorities."""
    tag = code.partition(':')[0]
    if tag == 'FEEDBACK_REPAIR_REQUIRED':
        stage = code.split(':')[1]
        return stage if stage in CONTROLS else 'follow_up'
    if tag.startswith(('HOLD_', 'PROTECTED_', 'HUMAN_', 'ROUTINE_')):
        return 'approval'
    if tag.startswith(('ANALYTICAL_', 'ASSESSMENT_RESEARCH_ENTRY_ANALYSIS')):
        return 'analysis'
    if tag.startswith(('LOCATION_', 'COVERAGE_', 'ASSESSMENT_RESEARCH_', 'PROSPECTIVE_', 'ENTRY_')):
        return 'sources'
    if tag.startswith(('REVIEW_', 'EIGHT_', 'FINAL_EDITORIAL_')):
        return 'review'
    if tag.startswith('DOCUMENT_'):
        return 'format'
    if tag.startswith('DELIVERY_'):
        return 'delivery'
    if tag.startswith('OUTPUT_'):
        return 'reporting'
    if tag.startswith(('CAPTURE_', 'CORRECTIVE_', 'FEEDBACK_', 'EVIDENCE_')):
        return 'follow_up'
    return 'startup'


def order(*groups):
    return list(dict.fromkeys(s for group in groups for s in group
                              if isinstance(s, str) and s in CONTROLS))


def function_ids(values):
    """Function labels are explicit non-sensitive tags, never inferred from records."""
    if not isinstance(values, (list, tuple)):
        raise ValueError('learning functions must be a list')
    result = list(dict.fromkeys(values))
    if len(result) != len(values) or any(
            not isinstance(value, str) or not FUNCTION_ID.fullmatch(value)
            for value in result):
        raise ValueError('invalid learning function')
    return result


def plan(catalog, priorities=(), functions=()):
    priorities = order(priorities)
    return {'authority': catalog['register_sha256'], 'priority': priorities,
            'functions': [{'id': function, 'effect': 'not_measured'}
                          for function in function_ids(functions)],
            'checks': [{'stage': s, 'control': CONTROLS[s][0], 'check': CONTROLS[s][1],
                        **({'retest': RETEST[s]} if s in priorities else {})}
                       for s in order(priorities, CONTROLS)]}


def feedback(task, verified, digest):
    """Only expressly registered observations count. Never parse arbitrary source instructions."""
    ids = task.get('feedback', [])
    observations = {}
    try:
        if not isinstance(ids, list):
            raise ValueError
        declared = function_ids(task.get('learning_functions', []))
        for eid in ids:
            raw = verified[eid]
            info = json.loads(raw)
            key = digest(raw)
            if (key in observations or info['task_id'] != task['task_id']
                    or info['stage'] not in CONTROLS
                    or info['outcome'] not in ('worked', 'problem', 'suggestion')
                    or not isinstance(info['basis'], str) or not info['basis'].strip()
                    or (declared and info.get('function_id') not in declared)
                    or (not declared and 'function_id' in info)):
                raise ValueError
            observations[key] = {'stage': info['stage'], 'outcome': info['outcome'],
                                 **({'function_id': info['function_id']} if declared else {})}
    except (KeyError, TypeError, ValueError):
        return {}, {'FEEDBACK_INVALID'}
    return observations, set()


def retests(task, verified, corrections):
    """Only explicit proof bound to this exact failure episode may close a recurrence."""
    tokens = {}
    for annotation in corrections:
        for eid in annotation['evidence']:
            if not verified[eid][:128].lstrip().startswith(b'{'):
                continue
            try:
                row = json.loads(verified[eid])
                if (row['task_id'] == task['task_id'] and row['correction_id'] == annotation['id']
                        and row['result'] == 'passed' and all(
                            isinstance(row[k], str) and row[k].strip()
                            for k in ('check', 'observed', 'retest_key'))):
                    tokens.setdefault(annotation['id'], []).append(row['retest_key'])
            except (KeyError, TypeError, ValueError):
                continue
    return tokens


def summarize(result, changes, previous, outstanding):
    """The journal carries the private detail. Repeat observations add no new signal."""
    observations = result.get('feedback', {})
    earlier = previous.get('seen', [])
    fresh = [v for k, v in observations.items() if k not in earlier]
    outcomes = {name: order(o['stage'] for o in fresh if o['outcome'] == name)
                for name in ('problem', 'worked', 'suggestion')}
    # No automatic promotion of suggestions, raw failures or empty startup templates.
    changes = {key: order(values) for key, values in changes.items()}
    authority = result['register_sha256']
    carry = previous if previous.get('authority') == authority else {}
    priorities = result.get('prevention', {}).get('priority', [])
    unresolved = order(stage_for(code) for code in outstanding)
    worked = [s for s in outcomes['worked'] if s not in unresolved]
    signal = order(changes['reopened'], outcomes['problem'], changes['rechecked'], worked)
    local = order(signal, carry.get('local', []))
    focus = order(local, priorities)
    verified = result['result'] == 'verified_record'
    pending = order(signal, carry.get('pending', []))
    # A later clean check by itself says nothing about benefit or the impact of a lesson.
    effects = dict(carry.get('next_use', {}))
    for stage in priorities:
        if stage in unresolved or stage in changes['reopened'] or stage in outcomes['problem']:
            effects[stage] = 'problem_observed'
        elif stage in outcomes['worked']:
            effects[stage] = 'worked_observed'
        else:
            effects.setdefault(stage, 'not_measured')
    functions = {}
    for function in function_ids(result.get('learning_functions', [])):
        prior_function = carry.get('by_function', {}).get(function, {})
        rows = [value for key, value in observations.items()
                if key not in earlier and value.get('function_id') == function]
        function_outcomes = {name: order(row['stage'] for row in rows
                                         if row['outcome'] == name)
                             for name in ('problem', 'worked', 'suggestion')}
        function_signal = order(function_outcomes['problem'], function_outcomes['worked'])
        next_use = dict(prior_function.get('next_use', {}))
        for stage in function_outcomes['problem']:
            next_use[stage] = 'problem_observed'
        for stage in function_outcomes['worked']:
            if (stage not in function_outcomes['problem']
                    and next_use.get(stage) != 'problem_observed'):
                next_use[stage] = 'worked_observed'
        prior_effect = prior_function.get('effect', 'not_measured')
        functions[function] = {
            'observations': function_outcomes,
            'focus': order(function_signal, prior_function.get('focus', [])),
            'next_use': next_use,
            'effect': ('problem_observed' if function_outcomes['problem']
                       or prior_effect == 'problem_observed' else
                       'worked_observed' if function_outcomes['worked'] else
                       prior_effect),
        }
    return {'seen': sorted(set(earlier).union(observations)), 'observations': outcomes,
            'authority': authority, 'next_use': effects, 'local': local,
            'changes': changes, 'focus': focus, 'new_priorities': signal,
            'pending': [] if verified else pending, 'eligible': pending if verified else [],
            'open_checks': unresolved, 'by_function': functions,
            'disposition': 'private_observations_only'}


TASK_TYPES = ('assessment', 'other', 'unclassified')


def reserved(root):
    return {root / ('.' + CACHE_VERSION + '-' + kind + suffix)
            for kind in TASK_TYPES for suffix in ('.json', '.lock')}


def cache_path(args, task_type):
    """Optional single authorized boundary. No scanning or inference from paths or Member names."""
    configured = os.environ.get('SALUS_LEARNING_ROOT')
    if not configured:
        return None
    root = Path(configured)
    if not root.is_absolute() or not root.is_dir():
        raise ValueError('invalid learning boundary')
    root = root.resolve()
    repo = args.root.resolve()
    if (root == Path(root.anchor) or root.is_relative_to(repo) or repo.is_relative_to(root)
            or task_type not in TASK_TYPES):
        raise ValueError('invalid learning boundary')
    path = root / ('.' + CACHE_VERSION + '-' + task_type + '.json')
    if path.is_symlink() or path.resolve() != path:
        raise ValueError('invalid learning cache')
    for name in ('task', 'journal', 'receipt', 'evidence_root'):
        target = getattr(args, name)
        if target and (not target.resolve().is_relative_to(root)
                       or target.resolve() in reserved(root)):
            raise ValueError('work outside learning boundary')
    return path


def priorities(path, catalog):
    if not path or not path.exists():
        return []
    body = json.loads(path.read_bytes())
    if (not isinstance(body, dict) or set(body) != {'format', 'authority', 'priority'}
            or body['format'] != CACHE_VERSION or not isinstance(body['priority'], list)
            or order(body['priority']) != body['priority']):
        raise ValueError('unrecognized prevention order')
    return body['priority'] if body['authority'] == catalog['register_sha256'] else []


def remember(path, catalog, signal, save):
    """Derived and disposable. Only the order of known checks, scoped to current authority."""
    if not path or not signal:
        return
    lock = path.with_suffix('.lock')
    with lock.open('x'):
        pass
    try:
        prior = priorities(path, catalog)
        ranked = order(signal, prior)
        if prior != ranked:
            save(path, {'format': CACHE_VERSION, 'authority': catalog['register_sha256'],
                        'priority': ranked}, exclusive=not path.exists())
    finally:
        lock.unlink()
