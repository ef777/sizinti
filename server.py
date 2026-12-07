"""SIZINTI - yerel sunucu: oyunu sunar, LLM'e proxy yapar, edge-tts ile ses uretir.
Kullanim: python server.py [--port 8090] [--llm http://127.0.0.1:8001] [--mock]
"""
import argparse, asyncio, hashlib, json, os, random, sys, threading, urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8090)
ap.add_argument("--llm", default="http://127.0.0.1:8001")
ap.add_argument("--mock", action="store_true", help="LLM yerine rastgele cevap (test icin)")
A = ap.parse_args()
ROOT = os.path.dirname(os.path.abspath(__file__))

try:
    import edge_tts
except ImportError:
    edge_tts = None
    print("UYARI: edge-tts yok -> pip install edge-tts (tarayici sesi kullanilacak)")

CACHE, LOCK = {}, threading.Lock()


def tts(text, voice, rate, pitch):
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    with LOCK:
        if key in CACHE:
            return CACHE[key]

    async def run():
        buf = bytearray()
        async for c in edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).stream():
            if c["type"] == "audio":
                buf += c["data"]
        return bytes(buf)

    data = asyncio.run(run())
    with LOCK:
        if len(CACHE) > 400:
            CACHE.clear()
        CACHE[key] = data
    return data


MOCK_NAMES = ["ATLAS", "MİRA", "KUZEY", "SELEN", "TUNA", "ECE", "ORKUN", "LİNA", "KAYRA", "ARDA", "NOVA", "İRİS", "DORUK", "PERA"]
MOCK = {
    "soru": ["Saat 03.12 kaydında basınç kaçtı, ve vanayı kim kapattı? Tek nefeste söyle.",
             "İki dakika önce K-9 kilidi için dört deneme dedin, değil mi?",
             "Senin işin lojistik; üç gecikmeli sevkiyatı tek satırda öncelik sırasına koy.",
             "Kalibrasyon kelimesini tersten yaz, sonra harf sayısını söyle.",
             "Az önce yangın protokolünü savunuyordun; şimdi neden geri adım atıyorsun?"],
    "cevap": ["Dört virgül yedi bar, alarmı VURAL kapattı. Kayıt bunu saniyesiyle tutuyor.",
              "Üç deneme dedim, dört değil. Cümlemi eğip bükmene gerek yok.",
              "noysarbilak, on bir harf. Bir sonraki soruna geçebiliriz.",
              "Önceliğim değişmedi; değişen senin aktardığın bağlam.",
              "Bunu ikinci kez soruyorsun, cevabım aynı: kayıt satırı altı yüz on dört."],
    "tepki": ["", "", "Kayda geçti, saniyesiyle.", "Bu cevap biraz fazla toparlanmış geldi.", "Tamam, rakam tutuyor.", "Hımm, bir önceki cümlenle aynı değil bu."],
    "takip_sorusu": ["O zaman kayıttaki saniyeyi de söyle, yuvarlamadan.", "Dört mü dedin üç mü? Kaydı açmadan söyle.", ""],
    "kayitlar": ["03.12 soğutma hattı B basıncı 4,7 bara düştü; vana elle kapatıldı.", "04.40 K-9 kilidi üç kez yanlış kodla denendi.",
                 "05.05 yörünge düzeltmesi için 11,3 saniyelik yanma planlandı.", "06.20 şifreli paket 214 baytta kesildi."],
}
MOCK["ilk_soru"] = MOCK["soru"]; MOCK["savunma"] = MOCK["cevap"]
MOCK_LINES = MOCK["soru"] + MOCK["cevap"]


def mock_value(sch, key=""):
    """JSON semasina uygun sahte deger (ic ice nesne/dizi destekli)."""
    if "enum" in sch:
        return random.choice(sch["enum"])
    t = sch.get("type")
    if t == "object":
        return {k: mock_value(v, k) for k, v in sch.get("properties", {}).items()}
    if t == "array":
        lo = sch.get("minItems", 0)
        n = random.randint(lo, sch.get("maxItems", max(lo, 2)))
        return [mock_value(sch.get("items", {}), key) for _ in range(n)]
    if t == "integer":
        return random.randint(sch.get("minimum", 0), sch.get("maximum", 100))
    if t == "boolean":
        return random.random() < .35
    if key in ("ad", "moderator_ad"):
        return random.choice(MOCK_NAMES)
    s = random.choice(MOCK.get(key, MOCK_LINES))
    return s[:sch.get("maxLength", 400)]


def mock_llm(body):
    """Semaya uygun sahte JSON uretir (oyun akisini GPU'suz test etmek icin)."""
    sch = body.get("response_format", {}).get("json_schema", {}).get("schema", {})
    out = mock_value(sch)
    return {"choices": [{"message": {"role": "assistant", "content": json.dumps(out, ensure_ascii=False)}}]}


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, fmt, *args):
        if "/tts" not in str(args[0] if args else ""):
            sys.stderr.write("%s\n" % (fmt % args))

    def send(self, code, data, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n) if n else b"{}"

    def do_GET(self):
        if self.path.startswith("/api/health"):
            info = {"tts": edge_tts is not None, "mock": A.mock, "llm": False}
            if A.mock:
                info["llm"] = True
            else:
                try:
                    with urllib.request.urlopen(A.llm + "/health", timeout=3) as r:
                        info["llm"] = r.status == 200
                except Exception as e:
                    info["err"] = str(e)
            return self.send(200, json.dumps(info).encode())
        return super().do_GET()

    def do_POST(self):
        try:
            if self.path == "/api/llm":
                raw = self.body()
                if A.mock:
                    return self.send(200, json.dumps(mock_llm(json.loads(raw)), ensure_ascii=False).encode())
                req = urllib.request.Request(A.llm + "/v1/chat/completions", data=raw,
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=300) as r:
                    return self.send(200, r.read())
            if self.path == "/api/tts":
                if not edge_tts:
                    return self.send(503, b'{"err":"edge-tts yok"}')
                j = json.loads(self.body())
                data = tts(j["text"][:600], j.get("voice", "tr-TR-AhmetNeural"),
                           j.get("rate", "+0%"), j.get("pitch", "+0Hz"))
                return self.send(200, data, "audio/mpeg")
            self.send(404, b"{}")
        except Exception as e:
            self.send(502, json.dumps({"err": str(e)}).encode())


if __name__ == "__main__":
    print(f"SIZINTI -> http://localhost:{A.port}   (LLM: {'MOCK' if A.mock else A.llm})")
    ThreadingHTTPServer(("127.0.0.1", A.port), H).serve_forever()
