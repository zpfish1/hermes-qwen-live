import asyncio, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'hermes-src'))
from speech.voice import qwen_live as q
assert q.MODEL=='qwen-audio-4-live'
assert json.loads(q.packet('session.update'))['type']=='session.update'
async def fake():
    yield '{"type":"session.updated"}'
asyncio.run(q._handshake(fake()))
print('Offline protocol check passed')
