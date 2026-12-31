import asyncio, json, os, certifi
certifi.where=lambda: '/root/.ccr/ca-bundle.crt'
import edge_tts
sc=json.load(open('scenes.json')); os.makedirs('audio_edge',exist_ok=True)
async def main():
    for s in sc:
        c=edge_tts.Communicate(s['text'].replace('|',''),'ar-SA-HamedNeural',rate='+4%',proxy=os.environ['HTTPS_PROXY'])
        await c.save(f"audio_edge/{s['id']}.mp3")
asyncio.run(main())
