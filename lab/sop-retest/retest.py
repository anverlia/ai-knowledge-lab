import importlib.util, json
from pathlib import Path

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, Path(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

wiki = load('wiki', 'lab/wiki-relearn/check.py')
rag = load('rag', 'lab/rag/relearn-diagnostic.py')
agent = load('agent', 'lab/ai-agent/run.py')

# Freeze the expected results on new inputs before running each resolver.
wiki_expected = ['stable', '36h'], ['updated', '60h']
wiki.raw['old-extra'] = wiki.rec('calibration', '36h', end='2027-01-01', scope='BR')
wiki.raw['future-extra'] = wiki.rec('calibration', '60h', start='2027-01-01', scope='BR')
wiki.wiki['calibration'] = wiki.card('36h', 'old-extra')
w = [list(wiki.gated_answer('calibration','BR',d))
     for d in ('2026-12-29','2027-01-02')]
assert w == list(wiki_expected), w

fixture = {
    'documents': [
        {'id':'old', 'code':'P-99', 'scope':'A', 'from':'2025-01-01',
         'until':'2026-11-01', 'text':'P-99: feriado = 64 h.'},
        {'id':'valid', 'code':'P-99', 'scope':'A', 'from':'2026-11-01',
         'text':'P-99: dia útil = 9 h; feriado = 41 h.'}
    ],
    'questions': [{
        'id':'new-holiday', 'split':'test', 'question':'P-99: feriado?',
        'scope':'A','as_of':'2026-12-02','facet':'feriado',
        'expected_value':41,'evidence':['valid']
    }]
}
z=rag.run(fixture)
ra=[z[k]['questions'][0]['value'] for k in ('prefilter_top1_first_number','prefilter_top1_exact_facet')]
assert ra == [9,41], ra

# New combined route: migrate, temporary failure followed by retry, then an explicit stop.
tool = agent.FixtureReader({'primary': [['moved','history']], 'history': [['temporary',None],['deny',None]],
                            'archive':[['ok','should-not-read']]}, 4)
a = list(agent.bounded_workflow(tool))
assert a == ['deny',None] and tool.trace == [
    ['primary','moved'],['history','temporary'],['history','deny']], (a,tool.trace)

print(json.dumps({'wiki_effective_date':w,'rag_unbound_and_bound':ra,'agent_value':a,
                  'agent_actual_calls':tool.trace}, ensure_ascii=False, indent=2))
