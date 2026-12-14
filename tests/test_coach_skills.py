import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
BASE, EXP = ROOT / 'base', ROOT / 'experimental'
COACHES = {'ic-clients-problems-coach': 'IC - Clients & Problems Coach',
           'ic-productization-coach': 'IC - Productization Coach',
           'ic-value-pricing-coach': 'IC - Value & Pricing Coach',
           'ic-brand-coach': 'IC - Brand Coach', 'ic-pipeline-coach': 'IC - Pipeline Coach',
           'ic-sales-coach': 'IC - Sales Coach', 'ic-mindset-coach': 'IC - Mindset Coach',
           'ic-coach-finder': 'IC - Coach Finder',
           'ic-ai-employees-coach': 'IC - AI Employees Coach',
           'ic-cofounder-checkup': 'IC - Co-founder Check-up'}
NOUN = {'ic-cofounder-checkup': ('check-up', 'Do not run the check-up from memory')}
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
    noun, from_memory = NOUN.get(coach, ('coach', 'Do not coach from memory'))
    assert STOP.replace('this coach', f'this {noun}') in flat
    assert from_memory in flat
    assert len(body.strip().splitlines()) <= 25
    assert '-thin' not in body
    assert yaml.safe_load((folder / 'agents/openai.yaml').read_text())['interface']['display_name'] == display
    expected = {'SKILL.md', 'agents'} | ({'scripts'} if coach == 'ic-pipeline-coach' else set())
    assert {p.name for p in folder.iterdir()} == expected
    assert {p.name for p in (folder / 'agents').iterdir()} == {'openai.yaml'}


def test_checkup_short_description():
    meta = yaml.safe_load((BASE / 'skills/ic-cofounder-checkup/agents/openai.yaml').read_text())
    assert meta == {'interface': {
        'display_name': 'IC - Co-founder Check-up',
        'short_description': 'Keep your co-founder AI current with where your business is moving'}}


def test_only_the_ten_skills():
    assert {p.name for p in (BASE / 'skills').iterdir() if p.is_dir()} == set(COACHES)


def test_display_name_and_version():
    mkt = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
    assert mkt['version'] == '2.3.0'
    stable = next(p for p in mkt['plugins'] if p['name'] == 'indecollective')
    assert stable['displayName'] == 'IndeCollective Coach' and stable['version'] == '2.3.0'
    assert json.loads((BASE / '.codex-plugin/plugin.json').read_text())['interface']['displayName'] == 'IndeCollective Coach'


def test_codex_descriptions_say_nine():
    for path in (BASE / '.codex-plugin/plugin.json', ROOT / '.codex-plugin/plugin.json'):
        long = json.loads(path.read_text())['interface']['longDescription']
        assert long.startswith('Nine IndeCollective coaches and a co-founder check-up') and 'AI employees' in long


def test_onboarding_says_how_to_call_a_coach():
    text = (ROOT / 'docs/member-onboarding.md').read_text()
    assert '/ic' in text and '@IC' in text and 'Coach Finder' in text


def test_no_materials_or_extra_scripts():
    dirs = [p for root in (BASE, EXP) for p in root.rglob('*') if p.is_dir()]
    assert not [p for p in dirs if p.name in {'references', 'assets'}]
    scripts = [p for p in dirs if p.name == 'scripts']
    assert scripts == [BASE / 'skills/ic-pipeline-coach/scripts']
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
