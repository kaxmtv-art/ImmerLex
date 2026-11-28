"""Озвучивает казахские фразы из audio/kk/texts.json нейросетевым голосом.
По умолчанию — бесплатный открытый голос ISSAI (Piper, kk_KZ-issai-high, CC BY 4.0), без ключей.
Либо один из ключей в переменных окружения:
  AZURE_TTS_KEY + AZURE_TTS_REGION  (Microsoft Azure, голос kk-KZ-AigulNeural / kk-KZ-DauletNeural)
  YANDEX_API_KEY                    (Yandex SpeechKit, голос amira / madi)
Готовые mp3 кладёт в audio/kk/<hash>.mp3 и обновляет audio/kk/index.json."""
import json, os, sys, time, urllib.request, urllib.parse
from xml.sax.saxutils import escape

D = os.path.join(os.path.dirname(__file__), "..", "audio", "kk")
VOICE = os.environ.get("TTS_VOICE", "").strip()

def norm(t): return " ".join(t.split())
def key(t):
    h = 0x811C9DC5
    for ch in norm(t):
        h ^= ord(ch); h = (h * 0x01000193) & 0xFFFFFFFF
    return format(h, "08x")

def azure(text):
    reg, k = os.environ["AZURE_TTS_REGION"], os.environ["AZURE_TTS_KEY"]
    v = VOICE if VOICE.startswith("kk-KZ") else "kk-KZ-AigulNeural"
    ssml = f'<speak version="1.0" xml:lang="kk-KZ"><voice name="{v}"><prosody rate="-5%">{escape(text)}</prosody></voice></speak>'
    req = urllib.request.Request(f"https://{reg}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml.encode("utf-8"), headers={
        "Ocp-Apim-Subscription-Key": k, "Content-Type": "application/ssml+xml",
        "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3", "User-Agent": "immerlex-tts"})
    return urllib.request.urlopen(req, timeout=60).read()

def yandex(text):
    v = VOICE if VOICE in ("amira", "madi") else "amira"
    data = urllib.parse.urlencode({"text": text, "lang": "kk-KK", "voice": v, "format": "mp3", "speed": "0.95"}).encode()
    req = urllib.request.Request("https://tts.api.cloud.yandex.net/speech/v1/tts:synthesize", data=data,
        headers={"Authorization": "Api-Key " + os.environ["YANDEX_API_KEY"]})
    return urllib.request.urlopen(req, timeout=60).read()

PIPER = os.path.join(os.path.dirname(__file__), "piper-model", "kk_KZ-issai-high.onnx")
def piper(text):
    import subprocess, tempfile
    spk = VOICE.split(":")[1] if VOICE.startswith("piper:") else "0"
    with tempfile.TemporaryDirectory() as td:
        w, m = os.path.join(td, "a.wav"), os.path.join(td, "a.mp3")
        subprocess.run(["piper", "--model", PIPER, "--speaker", spk, "--length_scale", "1.05", "--output_file", w], input=text.encode("utf-8"), check=True, capture_output=True)
        import shutil
        ff = shutil.which("ffmpeg")
        if not ff:
            import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([ff, "-loglevel", "error", "-y", "-i", w, "-ac", "1", "-b:a", "64k", m], check=True)
        return open(m, "rb").read()

def main():
    if VOICE.startswith("piper") or not (os.environ.get("AZURE_TTS_KEY") or os.environ.get("YANDEX_API_KEY")):
        fn, name = piper, "Piper ISSAI"
    elif os.environ.get("AZURE_TTS_KEY") and os.environ.get("AZURE_TTS_REGION"): fn, name = azure, "Azure"
    elif os.environ.get("YANDEX_API_KEY"): fn, name = yandex, "Yandex"
    else: sys.exit("Нет ключа: добавьте секрет AZURE_TTS_KEY + AZURE_TTS_REGION или YANDEX_API_KEY")
    texts = json.load(open(os.path.join(D, "texts.json"), encoding="utf-8"))
    force = os.environ.get("TTS_FORCE") == "1"
    done, made, fail = [], 0, 0
    for t in texts:
        k = key(t); p = os.path.join(D, k + ".mp3")
        if os.path.exists(p) and not force: done.append(k); continue
        try:
            a = fn(norm(t))
            if len(a) < 500: raise ValueError("пустой ответ")
            open(p, "wb").write(a); done.append(k); made += 1; time.sleep(0.2)
        except Exception as e:
            fail += 1; print("Ошибка:", t[:40], e, file=sys.stderr)
    json.dump(sorted(set(done)), open(os.path.join(D, "index.json"), "w"))
    print(f"{name}: новых {made}, всего {len(done)}, ошибок {fail}")
    if fail and not made: sys.exit(1)

if __name__ == "__main__": main()
