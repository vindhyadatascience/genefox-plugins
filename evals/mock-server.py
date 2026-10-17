#!/usr/bin/env python3
"""Offline MCP counterpart of the canned Claude plugin-eval responses.

Use only for evaluation: GENEFOX_BIN=/absolute/path/to/mock-server.py.
No dataset, network, credential, archive, or figure writes are performed.
"""
import json
import os
import sys
from pathlib import Path


FIXTURES = Path(__file__).resolve().parent / 'mocks' / 'genefox'
# GENEFOX_EVAL_PROFILE=pro serves a Pro-granted server: the public tools plus the GeneFox Pro
# tools captured in ../evals-pro/mocks/genefox, whose canned responses live there too.
PRO_FIXTURES = Path(__file__).resolve().parent.parent / 'evals-pro' / 'mocks' / 'genefox'
PRO = os.environ.get('GENEFOX_EVAL_PROFILE') == 'pro'
TOOLS = json.loads((FIXTURES / '_tools.json').read_text())
PRO_NAMES = set()
if PRO:
    PRO_TOOLS = json.loads((PRO_FIXTURES / '_tools.json').read_text())['tools']
    PRO_NAMES = {tool['name'] for tool in PRO_TOOLS}
    TOOLS = {'tools': TOOLS['tools'] + PRO_TOOLS}
INITIALIZE = json.loads((FIXTURES / '_initialize.json').read_text())


def response(request):
    method = request.get('method')
    if method == 'initialize':
        result = dict(INITIALIZE)
        result['protocolVersion'] = request.get('params', {}).get('protocolVersion', result['protocolVersion'])
        return {'result': result}
    if method == 'ping':
        return {'result': {}}
    if method == 'tools/list':
        return {'result': TOOLS}
    if method == 'tools/call':
        name = request.get('params', {}).get('name')
        known = {tool['name'] for tool in TOOLS['tools']}
        if not isinstance(name, str) or name not in known:
            return {'error': {'code': -32602, 'message': 'Unknown evaluation tool.'}}
        directory = PRO_FIXTURES if name in PRO_NAMES else FIXTURES
        text = (directory / (name + '.md')).read_text().split('---', 2)[2].strip()
        return {'result': {'content': [{'type': 'text', 'text': text}], 'isError': False}}
    return {'error': {'code': -32601, 'message': 'Method not found.'}}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'doctor':
        print('Offline evaluation fixtures: ready (no live datasets).')
        return
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Invalid JSON.'}}), flush=True)
            continue
        if not isinstance(request, dict) or not isinstance(request.get('method'), str) or not isinstance(request.get('params', {}), dict):
            print(json.dumps({'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid request.'}}), flush=True)
            continue
        if 'id' not in request:
            continue
        reply = {'jsonrpc': '2.0', 'id': request['id']}
        reply.update(response(request))
        print(json.dumps(reply, separators=(',', ':')), flush=True)


if __name__ == '__main__':
    main()
