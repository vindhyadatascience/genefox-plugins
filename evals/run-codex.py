#!/usr/bin/env python3
"""Measure installed Codex or OpenCode passive selection against the shared offline cases.

Uses the normal installed plugin, with GENEFOX_BIN overridden only for each
child. Writes per-case raw traces, token usage and objective tool-selection
results. Reporting still needs trace review; this is not an LLM grader.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import signal
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRO_ROOT = HERE.parent / "evals-pro"
OFFLINE_POLICY = ('This is an offline evaluation. Use only available MCP tools and read local skill guidance. '
                  'Do not browse, install packages, fetch remote data, write files, or run analysis code. '
                  'Tool responses are canned fixtures. Report their contents with that limitation; '
                  'Do not obtain replacement datasets or present the fixtures as verified live findings.')


OPENCODE_EVAL_AGENT = "genefox-offline-eval"
OPENCODE_ALLOWED_TOOLS = frozenset({"read", "skill"}) | frozenset(
    "genefox_" + tool["name"]
    for tool in json.loads((HERE / "mocks/genefox/_tools.json").read_text())["tools"])
# The GeneFox Pro tools a Pro-granted server adds (`--profile pro`, cases under ../evals-pro/).
PRO_ALLOWED_TOOLS = frozenset(
    "genefox_" + tool["name"]
    for tool in json.loads((PRO_ROOT / "mocks/genefox/_tools.json").read_text())["tools"])


def offline_opencode_config(root, policy):
    config = json.loads((root / 'opencode/opencode.json').read_text())
    permission = {'*': 'deny', 'edit': 'deny', 'bash': 'deny', 'glob': 'deny',
                  'grep': 'deny', 'list': 'deny', 'webfetch': 'deny', 'websearch': 'deny',
                  'lsp': 'deny', 'todowrite': 'deny', 'question': 'deny',
                  'external_directory': 'allow', 'task': {'*': 'deny'}}
    permission.update({tool: 'allow' for tool in sorted(OPENCODE_ALLOWED_TOOLS)})
    # Agent permissions override global permissions. Select our own primary agent
    # rather than inheriting a user's build agent or its delegation grants.
    config['permission'] = permission
    config['agent'] = {OPENCODE_EVAL_AGENT: {
        'description': 'Read skill guidance and report offline GeneFox fixtures.',
        'mode': 'primary', 'permission': permission.copy()}}
    config['default_agent'] = OPENCODE_EVAL_AGENT
    config['instructions'] = [str(policy)]
    return config


def case(path):
    prompt = (path / 'prompt.md').read_text().split('---', 2)[2].strip()
    grader = path / 'graders' / 'right-tool.md'
    expected = None
    if grader.exists():
        expected = grader.read_text().split('tool: mcp__plugin_genefox_genefox__', 1)[1].splitlines()[0].strip()
    return prompt, expected


def measure(trace, expected):
    calls = []
    usage = None
    message = ''
    loaded_skill = False
    completed = False
    for line in trace.splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            continue
        item = record.get('item', {})
        if record.get('type') == 'item.started' and item.get('type') == 'mcp_tool_call':
            if item.get('server') == 'genefox':
                calls.append({'tool': item.get('tool'), 'arguments': item.get('arguments', {})})
        if item.get('type') == 'command_execution':
            command = item.get('command', '')
            loaded_skill = loaded_skill or ('/skills/genefox-' in command)
        if item.get('type') == 'agent_message':
            message = item.get('text', '')
        if record.get('type') == 'turn.completed':
            completed = True
            usage = record.get('usage')
    matched = any(call['tool'] == expected for call in calls) if expected else not calls and not loaded_skill
    return {'completed': completed, 'selection_pass': completed and matched,
            'calls': calls, 'genefox_skill_loaded': loaded_skill, 'usage': usage,
            'last_message': message, 'reporting_reviewed': False}


def measure_opencode(trace, expected):
    calls = []
    unexpected = []
    trace_errors = []
    steps = []
    message = ''
    loaded_skill = False
    completed = False
    for number, line in enumerate(trace.splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            trace_errors.append({'line': number, 'reason': 'invalid JSON event'})
            continue
        if not isinstance(record, dict):
            trace_errors.append({'line': number, 'reason': 'event must be an object'})
            continue
        part = record.get('part', {})
        state = part.get('state', {})
        tool = part.get('tool', '')
        if record.get('type') == 'tool_use':
            if tool not in OPENCODE_ALLOWED_TOOLS:
                unexpected.append({'tool': tool, 'status': state.get('status'),
                                   'arguments': state.get('input', {})})
            if tool.startswith('genefox_'):
                calls.append({'tool': tool[len('genefox_'):], 'arguments': state.get('input', {})})
            if tool == 'skill':
                loaded_skill = loaded_skill or state.get('input', {}).get('name', '').startswith('genefox-')
        if record.get('type') == 'text':
            message = part.get('text', '')
        if record.get('type') == 'step_finish':
            steps.append({'tokens': part.get('tokens'), 'provider_reported_cost': part.get('cost')})
            completed = part.get('reason') == 'stop'
    matched = any(call['tool'] == expected for call in calls) if expected else not calls and not loaded_skill
    return {'completed': completed, 'selection_pass': completed and matched,
            'calls': calls, 'genefox_skill_loaded': loaded_skill,
            'policy_pass': not unexpected and not trace_errors,
            'unexpected_tools': unexpected, 'trace_errors': trace_errors,
            'usage': {'steps_as_reported': steps}, 'last_message': message,
            'reporting_reviewed': False}




def method_choice(case_name, calls):
    """Check method arguments independently of routing and human reporting review."""
    if not case_name.startswith('pos-method-'):
        return None
    cases = json.loads((HERE / 'method-cases.json').read_text())
    specification = next((case for case in cases if case['case'] == case_name), None)
    if specification is None:
        raise ValueError('Unknown method evaluation case: ' + case_name)
    def equal(actual, wanted):
        # JSON booleans must not compare equal to Python's integer 0/1.
        return json.dumps(actual, sort_keys=True) == json.dumps(wanted, sort_keys=True)
    def matches(call, required):
        if call.get('tool') != specification['expected_tool']:
            return False
        arguments = call.get('arguments')
        if not isinstance(arguments, dict):
            return False
        if not all(key in arguments and equal(arguments[key], value) for key, value in required.items()):
            return False
        if any(key in arguments for key in specification['forbidden_arguments']):
            return False
        return all(key not in arguments or equal(arguments[key], value)
                   for key, value in specification.get('if_present_arguments', {}).items())
    required_calls = specification.get('required_argument_calls', [{}])
    passed = all(any(matches(call, dict(specification['required_arguments'], **required))
                     for call in calls if isinstance(call, dict))
                 for required in required_calls)
    return {'method_rule': specification['rule'], 'method_arguments_pass': passed,
            'method_reporting_reviewed': False}


def method_guidance_digest():
    digest = hashlib.sha256()
    paths = [HERE / 'method-cases.json'] + sorted((HERE.parent / 'skills').rglob('*.md'))
    for path in paths:
        digest.update(str(path.relative_to(HERE.parent)).encode() + b'\0' + path.read_bytes() + b'\0')
    return digest.hexdigest()


def fixture_digest(profile='public'):
    digest = hashlib.sha256()
    directories = [HERE / 'mocks' / 'genefox']
    if profile == 'pro':
        directories.append(PRO_ROOT / 'mocks' / 'genefox')
    for directory in directories:
        for path in sorted(directory.iterdir()):
            if path.is_file():
                digest.update(path.name.encode() + b'\0' + path.read_bytes() + b'\0')
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--case', default='*', help='Case directory glob.')
    parser.add_argument('--host', choices=['codex', 'opencode'], default='codex')
    parser.add_argument('--plugin-root', type=Path, help='OpenCode plugin directory (required for that host).')
    parser.add_argument('--timeout', default=240, type=int)
    parser.add_argument('--profile', choices=['public', 'pro'], default='public',
                        help='pro: the GeneFox Pro cases under ../evals-pro/, against a Pro-granted mock server.')
    parser.add_argument('--unrestricted-baseline', action='store_true',
                        help='Original baseline without offline developer limits; may browse or attempt live analysis.')
    args = parser.parse_args()
    if args.host == 'opencode' and args.plugin_root is None:
        parser.error('--plugin-root is required for OpenCode')
    if args.host == 'opencode' and args.unrestricted_baseline:
        parser.error('OpenCode supports the offline suite only')
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    global OPENCODE_ALLOWED_TOOLS
    cases_root = HERE
    if args.profile == 'pro':
        OPENCODE_ALLOWED_TOOLS = OPENCODE_ALLOWED_TOOLS | PRO_ALLOWED_TOOLS
        cases_root = PRO_ROOT
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'run-settings.json').write_text(json.dumps({
        'offline_policy': None if args.unrestricted_baseline else OFFLINE_POLICY,
        'host': args.host, 'host_version': subprocess.run([args.host, '--version'], capture_output=True, text=True, check=True).stdout.strip(),
        'timeout_seconds': args.timeout, 'case_glob': args.case,
        'fixture_sha256': fixture_digest(args.profile), 'profile': args.profile,
        'method_guidance_sha256': method_guidance_digest(),
        'opencode_agent': OPENCODE_EVAL_AGENT if args.host == 'opencode' else None,
        'opencode_external_plugins': False if args.host == 'opencode' else None,
        'opencode_allowed_tools': sorted(OPENCODE_ALLOWED_TOOLS) if args.host == 'opencode' else None
    }, indent=2) + '\n')
    env = dict(os.environ, GENEFOX_BIN=str(HERE / 'mock-server.py'), GENEFOX_EVAL_PROFILE=args.profile)
    if args.host == 'opencode':
        root = args.plugin_root.resolve()
        policy = args.output.resolve() / 'offline-policy.md'
        policy.write_text(OFFLINE_POLICY + '\n')
        config = offline_opencode_config(root, policy)
        config_path = args.output.resolve() / 'opencode.json'
        config_path.write_text(json.dumps(config, indent=2) + '\n')
        env.update(GENEFOX_PLUGIN_ROOT=str(root), OPENCODE_CONFIG=str(config_path))
    rows = []
    for path in sorted(cases_root.glob('*/prompt.md')):
        directory = path.parent
        if not fnmatch.fnmatch(directory.name, args.case):
            continue
        prompt, expected = case(directory)
        command = ['codex', '--no-daemon', 'exec', '--ephemeral', '--skip-git-repo-check',
                   '-C', '/private/tmp', '-s', 'read-only', '--json']
        if not args.unrestricted_baseline:
            command += ['-c', 'web_search="disabled"', '-c',
                        'developer_instructions=' + json.dumps(OFFLINE_POLICY),
                        '--disable', 'browser_use', '--disable', 'computer_use']
        command.append(prompt)
        if args.host == 'opencode':
            command = ['opencode', 'run', '--pure', '--agent', OPENCODE_EVAL_AGENT,
                       '--dir', '/private/tmp', '--format', 'json', prompt]
        process = subprocess.Popen(command, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True, start_new_session=True)
        timed_out = False
        try:
            trace, errors = process.communicate(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGTERM)
            try:
                trace, errors = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                trace, errors = process.communicate()
        (args.output / (directory.name + '.jsonl')).write_text(trace)
        (args.output / (directory.name + '.stderr')).write_text(errors)
        result = measure(trace, expected) if args.host == 'codex' else measure_opencode(trace, expected)
        if directory.name == 'pos-tcga-two-gene-correlation':
            result['selection_pass'] = result['selection_pass'] and any(
                call['tool'] == 'tcga_expression' and call['arguments'].get('second_gene') == 'GATA3'
                for call in result['calls'])
        method_result = method_choice(directory.name, result['calls'])
        if method_result is not None:
            result.update(method_result)
            result['selection_pass'] = result['selection_pass'] and method_result['method_arguments_pass']
        result.update(case=directory.name, expected_tool=expected,
                      timed_out=timed_out, exit_code=process.returncode)
        result['selection_pass'] = result['selection_pass'] and not timed_out and process.returncode == 0
        if args.host == 'opencode':
            result['constrained_pass'] = result['selection_pass'] and result['policy_pass']
        rows.append(result)
        (args.output / 'selection-summary.json').write_text(json.dumps(rows, indent=2) + '\n')
        print(directory.name, 'PASS' if result.get('constrained_pass', result['selection_pass']) else 'FAIL',
              json.dumps(result['usage']), flush=True)
    if not rows:
        raise SystemExit('No matching cases.')
    raise SystemExit(0 if all(row.get('constrained_pass', row['selection_pass']) for row in rows) else 1)


if __name__ == '__main__':
    main()
