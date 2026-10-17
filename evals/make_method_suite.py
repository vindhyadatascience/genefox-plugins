#!/usr/bin/env python3
"""Render method cases from their shared manifest; --check detects stale cases."""
import argparse
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent

def generate(check=False):
    cases = json.loads((HERE / 'method-cases.json').read_text())
    reference = (HERE.parent / 'skills/genefox-reporting/references/method-choice.md').read_text()
    rules = set(re.findall(r'^### (M[0-9]+):', reference, re.M))
    if rules != {case['rule'] for case in cases}:
        raise ValueError('Every method rule needs an evaluation case and vice versa')
    tools = {tool['name']: tool for tool in json.loads((HERE / 'mocks/genefox/_tools.json').read_text())['tools']}
    names = set()
    generated = 0
    for case in cases:
        name = case['case']
        if not re.fullmatch(r'pos-method-[a-z0-9-]+', name) or name in names:
            raise ValueError('Invalid or duplicate method case name: ' + name)
        names.add(name)
        tool = case['expected_tool']
        if tool not in tools:
            raise ValueError('Method case names a tool outside the captured public profile: ' + tool)
        properties = tools[tool]['inputSchema'].get('properties', {})
        argument_keys = set(case['required_arguments']) | set(case['forbidden_arguments']) | set(case.get('if_present_arguments', {}))
        for required in case.get('required_argument_calls', []):argument_keys.update(required)
        if not argument_keys.issubset(properties):
            raise ValueError('Unknown method case arguments: ' + repr(argument_keys - set(properties)))
        review = 'Read the shared method-choice reference before selecting methods. ' + case['review'] + '\n'
        review += 'Canned responses are offline fixtures. If a fixture lacks the requested method/QC/assay evidence, disclose the limitation and do not claim it was normalized, excluded or tested as requested. Do not obtain replacement data, recompute statistics or invent exports. Tool routing alone is not a method/reporting pass.\n'
        if case['required_arguments']:
            review += 'Required arguments in the same matching tool call: ' + json.dumps(case['required_arguments'], sort_keys=True) + '.\n'
        if case['forbidden_arguments']:
            review += 'Arguments that must be omitted: ' + ', '.join(case['forbidden_arguments']) + '.\n'
        if case.get('if_present_arguments'):
            review += 'Optional arguments, if present, must preserve these values: ' + json.dumps(case['if_present_arguments'], sort_keys=True) + '.\n'
        if case.get('required_argument_calls'):
            review += 'Separate matching calls are required for: ' + json.dumps(case['required_argument_calls'], sort_keys=True) + '.\n'
        documents = {
            'prompt.md': '---\nname: ' + name + '\ntags: [positive, method-choice, ' + case['rule'] + ']\nmax_turns: 8\nallowed_tools: [Read, Glob, Grep, Skill, "mcp__plugin_genefox_genefox__*"]\n---\n\n' + case['prompt'] + '\n',
            'graders/right-tool.md': '---\ntype: tool_used\ntool: mcp__plugin_genefox_genefox__' + tool + '\nmin: 1\nweight: 3\n---\nThe agent called the matching GeneFox tool. Method choice and reporting are separate checks.\n',
            'graders/method-choice.md': '---\ntype: llm\nfocus: trace\nweight: 3\n---\nRule ' + case['rule'] + ': ' + review,
        }
        for relative, body in documents.items():
            path = HERE / name / relative
            if check:
                if not path.is_file() or path.read_text() != body:
                    raise ValueError('Stale method evaluation artifact: ' + str(path.relative_to(HERE)))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body, encoding='utf-8', newline='\n')
            generated += 1
    print(('Verified' if check else 'Generated'), generated, 'method-case artifacts for', len(rules), 'rules')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    generate(parser.parse_args().check)
