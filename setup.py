"""Windows PC only. Does not install into an existing Hermes checkout."""
import os, sys, subprocess, shutil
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
    run('git','-c','core.autocrlf=false','-c','core.longpaths=true','clone','--depth','1','--branch','v1.1.2','--config','core.autocrlf=false','--config','core.longpaths=true','https://github.com/NousResearch/hermes-agent.git',root,cwd=base)
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=commit:
        raise SystemExit('Unexpected source revision. Stopping.')
    run('git','apply','--check',base/'hermes.patch')
    run('git','apply',base/'hermes.patch')
    deps()
def deps():
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=commit:
        raise SystemExit('Source revision does not match Hermes v1.1.2.')
    run('git','apply','--reverse','--check',base/'hermes.patch')
    if py.exists():
        run(py,'-c',"import sys; sys.exit(0 if sys.version_info[:2] == (3,14) else 'Use a fresh Python 3.14 venv. The old venv has not been removed.')")
    uv=shutil.which('uv')
    if uv:
        # The upstream lock includes the exact live audio dependencies.
        env=dict(os.environ,UV_PROJECT_ENVIRONMENT=str(root/'venv'))
        subprocess.run([uv,'sync','--frozen','--no-dev','--extra','all','--extra','audio-io',
                        '--python',sys.executable,'--no-python-downloads'],cwd=root,env=env,check=True)
    else:
        if not py.exists():run(sys.executable,'-m','venv','venv')
        run(py,'-m','pip','install','-e','.[all,audio-io]')
    run(py,'-c','from speech.voice import qwen_live; import sounddevice, numpy, websockets')
    print('Python ready. Continue with README.md.')
if __name__=='__main__':
    if os.name!='nt':raise SystemExit('Use on native Windows.')
    if sys.version_info[:2]!=(3,14) or sys.maxsize < 2**32:
        raise SystemExit('This Windows setup uses Python 3.14 x64. Re-run with py -3.14 setup.py prepare or deps.')
    cmd=sys.argv[1] if len(sys.argv)>1 else ''
    if cmd not in ('prepare','deps'):raise SystemExit('setup.py prepare | deps')
    dict(prepare=prepare,deps=deps)[cmd]()
