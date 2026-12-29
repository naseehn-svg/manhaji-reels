"""Generate one mp3 per narration line with edge-tts. Usage: tts.py script.json outdir"""
import asyncio, json, os, sys
import certifi
_ca = os.environ.get("SSL_CERT_FILE")
if _ca:  # trust the session proxy's CA bundle instead of certifi's
    certifi.where = lambda: _ca
import edge_tts

async def main(script, out):
    cfg = json.load(open(script, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    for s in cfg["scenes"]:
        if not s.get("vo"): continue
        p = os.path.join(out, s["id"] + ".mp3")
        if os.path.exists(p) and os.path.getsize(p) > 0: continue
        for attempt in range(4):
            try:
                await edge_tts.Communicate(s["vo"], s.get("voice", cfg["voice"]), rate=s.get("rate", cfg.get("rate", "+0%")),
                                           proxy=os.environ.get("HTTPS_PROXY")).save(p)
                break
            except Exception as e:
                print("retry", s["id"], e); await asyncio.sleep(2 * (attempt + 1))
        print("ok", s["id"])
asyncio.run(main(sys.argv[1], sys.argv[2]))
