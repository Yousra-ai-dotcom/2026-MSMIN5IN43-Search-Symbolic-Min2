"""End-to-end offline archive -> common source -> notebook contract."""
import json
from pathlib import Path
import socket
import subprocess
import sys

from src.analysis.archives import ROOT


def test_cli_export_works_without_server(tmp_path):
    # Network operations fail in the subprocess, including any accidental LLM request.
    code = """import socket,sys
from src.benchmark import main
def forbidden(*a,**k): raise RuntimeError('Network forbidden in offline integration test')
socket.socket.connect=forbidden
raise SystemExit(main(['--history','--output',sys.argv[1]]))
"""
    result=subprocess.run([sys.executable,'-B','-c',code,str(tmp_path/'history')],cwd=ROOT,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    bundle=json.loads((tmp_path/'history/analysis.json').read_text())
    assert bundle['evaluation_count']==936 and len(bundle['experiments'])==15
    assert len((tmp_path/'history/records.jsonl').read_text().splitlines())==936


def test_notebook_uses_common_source_without_generation():
    notebook=json.loads((ROOT/'notebooks/benchmark_analysis.ipynb').read_text())
    code='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code')
    assert 'from src.analysis import' in code and 'load_history()' in code
    assert 'FINAL_RUNS' in code and "aggregate(records, 'primary')" in code
    assert 'LLMClient' not in code and 'requests.' not in code
    assert 'drop_duplicates' not in code
    headings='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='markdown')
    for i in range(1,12):assert f'## {i}.' in headings
