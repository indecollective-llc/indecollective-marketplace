import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
BASE, EXP = ROOT / 'base', ROOT / 'experimental'
COACHES = {'icp-coach': 'ICP Coach', 'productization-coach': 'Productization Coach',
           'value-pricing-coach': 'Value & Pricing Coach', 'brand-coach': 'Brand Coach',
           'pipeline-coach': 'Pipeline Coach', 'sales-coach': 'Sales Coach'}
STOP = ("I can't run this coach without the IndeCollective connector. Connect it and sign in "
        'with the email IndeCollective has on file. In ChatGPT, also select Refresh on the '
        'IndeCollective connection. Then ask me again.')
URL = 'https://aicoaches.indecollective.io/mcp'


def parts(path):
    _, front, body = path.read_text().split('---', 2)
    return yaml.safe_load(front), body


@pytest.mark.parametrize('coach,display', COACHES.items())
def test_coach_stub(coach, display):
    folder = BASE / 'skills' / coach
    meta, body = parts(folder / 'SKILL.md')
    flat = ' '.join(body.split())
    assert meta['name'] == coach
    assert meta['description'].startswith('Use when an IndeCollective member')
    assert 'Connector preview' not in meta['description']
    assert f'`get_coach` tool with `coach: "{coach}"`' in flat
    assert STOP in flat
    assert 'Do not coach from memory' in flat
    assert len(body.strip().splitlines()) <= 25
    assert '-thin' not in body
    assert yaml.safe_load((folder / 'agents/openai.yaml').read_text())['interface']['display_name'] == display
    expected = {'SKILL.md', 'agents'} | ({'scripts'} if coach == 'pipeline-coach' else set())
    assert {p.name for p in folder.iterdir()} == expected
    assert {p.name for p in (folder / 'agents').iterdir()} == {'openai.yaml'}


def test_no_materials_or_extra_scripts():
    dirs = [p for root in (BASE, EXP) for p in root.rglob('*') if p.is_dir()]
    assert not [p for p in dirs if p.name in {'references', 'assets'}]
    scripts = [p for p in dirs if p.name == 'scripts']
    assert scripts == [BASE / 'skills/pipeline-coach/scripts']
    assert {p.name for p in scripts[0].iterdir()} == {'brand_colors.py'}
    assert not [p for p in (EXP / 'skills').iterdir() if p.is_dir()]


def test_connector_bundled_in_both_channels():
    plugins = {p['name']: p for p in json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())['plugins']}
    expected = {'indecollective': {'type': 'http', 'url': URL}}
    assert plugins['indecollective']['mcpServers'] == expected
    assert plugins['indecollective-dev']['mcpServers'] == expected
    assert json.loads((BASE / '.codex-plugin/plugin.json').read_text())['mcpServers'] == './.mcp.json'
    assert json.loads((ROOT / '.codex-plugin/plugin.json').read_text())['mcpServers'] == './base/.mcp.json'
    assert json.loads((BASE / '.mcp.json').read_text())['mcpServers'] == expected
    assert not (ROOT / '.mcp.json').exists()
    assert not list(EXP.rglob('.mcp.json'))
    assert not (ROOT / '.claude-plugin/plugin.json').exists()
