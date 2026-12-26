import asyncio, json
from http.server import BaseHTTPRequestHandler
import edge_tts

VOICES = {"male": "km-KH-PisethNeural", "female": "km-KH-SreymomNeural"}

async def speak(text, voice):
    audio = b""
    async for c in edge_tts.Communicate(text, voice).stream():
        if c["type"] == "audio":
            audio += c["data"]
    return audio

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            voice = VOICES.get(data.get("gender"), VOICES["female"])
            audio = asyncio.run(speak(data["text"][:500], voice))
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.end_headers()
            self.wfile.write(audio)
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(str(e).encode())
