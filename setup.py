"""Windows PC only. Does not install into an existing Hermes checkout."""
import os, sys, subprocess, json, shutil
from pathlib import Path
base=Path(__file__).resolve().parent
root=base/'hermes-src'
py=root/'venv/Scripts/python.exe'
commit='d8778557d325ba4ad5c7da02ec9717c7e7b72e66'
def run(*args,cwd=root):
    subprocess.run(args,cwd=cwd,check=True)
def prepare():
    if root.exists():
        raise SystemExit('hermes-src already exists. Use a fresh folder or run setup.py deps for an already patched checkout.')
    run('git','-c','core.autocrlf=false','clone','--depth','1','--branch','v1.1.2','--config','core.autocrlf=false','https://github.com/NousResearch/hermes-agent.git',root,cwd=base)
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=commit:
        raise SystemExit('Unexpected source revision. Stopping.')
    run('git','apply','--check',base/'hermes.patch')
    run('git','apply',base/'hermes.patch')
    deps()
def deps():
    run('git','apply','--reverse','--check',base/'hermes.patch')
    if not py.exists():run(sys.executable,'-m','venv','venv')
    run(py,'-m','pip','install','-e','.[all]','websockets==15.0.1','numpy','sounddevice')
    run(py,'-c','from speech.voice import qwen_live; import sounddevice, numpy, websockets')
    print('Python ready. Continue with README.md.')
if __name__=='__main__':
    if os.name!='nt':raise SystemExit('Use on native Windows.')
    cmd=sys.argv[1] if len(sys.argv)>1 else ''
    if cmd not in ('prepare','deps'):raise SystemExit('setup.py prepare | deps')
    dict(prepare=prepare,deps=deps)[cmd]()
