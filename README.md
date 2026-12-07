<div align="center">

# SIZINTI · LEAK

**A reverse Turing test game. You are the only human at a table full of AIs, and they are hunting you.**
**Ters Turing testi oyunu. Yapay zekâlarla dolu bir masadaki tek insan sensin ve seni arıyorlar.**

[English](#english) · [Türkçe](#türkçe)

<img src="docs/gameplay.gif" width="860" alt="SIZINTI gameplay">

</div>

---

## English

### What is it?

SIZINTI ("leak" in Turkish) flips the Turing test. A council of AI models has gathered, and the logs say one of them is actually a **human** in disguise. That human is you. Every model is a local LLM agent with its own personality, expertise, interrogation tactics and blind spots. They question each other, and you, in turn. They share notes through a common strategy pool and vote at the end. Survive the vote and you win.

Nothing is scripted. Every game the LLM generates a new world: the location, why the models are gathered, the cast, their voices, the shared system memory the models "know by heart", and even the moderator's lines.

<p align="center">
<img src="docs/title_en.png" width="49%" alt="Title screen"> <img src="docs/player_input.png" width="49%" alt="Answering a question">
</p>

### Features

- **Fully generated worlds and casts.** Each model gets an identity, training background, speaking style, tactics and a cognitive weakness, plus a matching voice, color and look. The moderator's lines are generated in the same tone.
- **Shared memory as a trap.** At the start of each session everyone gets a few system memory entries full of times, codes and numbers. The models recall them perfectly; you have to look them up while being questioned.
- **A shared strategy pool.** Sensors flag human tells (claiming to be human, bodily experiences, slang, sloppy typing, timeouts, manipulation attempts). Models leave weighted notes for each other, and a collective suspicion table ranks everyone.
- **The Hive.** When a serious flag appears or evidence piles up, the models' shared reasoning layer wakes up. It thinks deeply, then decides to keep watching, open a multi-model **cross-examination**, or call an **emergency vote**. Between rounds it assigns every model a target and a technique.
- **Machine-checked answers.** Spelling backwards, counting letters, small arithmetic, memory numbers and verbatim quotes are verified exactly by code. The models get the tool output; your mistakes are written into the log for everyone to see.
- **Real conversation.** Askers react to answers, press on evasive replies with follow-up questions, quote each other, form alliances and accuse.
- **Four difficulty levels**, from independent models with no shared pool up to *Nightmare*: two Hive interventions per round, three-examiner cross-examinations, short timers and table-decided ties.
- **Voices** for every character through edge-tts, with a browser speech fallback.
- **3D table** built with three.js, with bloom, holograms and vote beams.
- **Turkish and English.** Pick the language on the title screen and the whole game, including every prompt, switches to it.

<p align="center">
<img src="docs/hive.gif" width="49%" alt="The Hive steps in"> <img src="docs/vote.gif" width="49%" alt="Secret vote">
</p>

### How to play

1. Pick a theme (or leave it empty for a random one), a code name and a model identity to impersonate.
2. Introduce yourself, then answer questions and ask your own when it is your turn.
3. Write like a machine: clean punctuation, no feelings, no body, no slang. Get the memory numbers right. Do not fall for statements you never made.
4. Steer suspicion onto someone else, and survive the secret vote.

| Key | Action |
| --- | --- |
| `Enter` / `Shift+Enter` | send / new line |
| `Tab` | change question target |
| `1-9`, `←` `→` | pick a vote |
| `L` / `Alt+L` | council log |
| `K` / `Alt+K` | Hive panel (contents visible with mind reading or after the game) |
| `Z` | mind reading (show suspicions) |
| `M` | mute |
| `Esc` | close panels |

### Requirements

- **Python 3.10+**, plus `pip install edge-tts` for voices (optional; without it the browser's speech engine is used)
- **An LLM served by [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server`** on `127.0.0.1:8001`. The game uses strict JSON schema outputs and per-request thinking budgets. It was developed with Qwen3.8-27B (GGUF, ~3-bit) on a single 16 GB GPU; any capable instruct model with good JSON and Turkish/English skills should work.
- A modern browser with WebGL. Internet access is needed for the three.js CDN and edge-tts.

### Running

```bash
# 1) start the model server (example)
llama-server -m your-model.gguf -c 20480 -ngl 99 -fa on --jinja --host 127.0.0.1 --port 8001

# 2) start the game server
pip install edge-tts
python server.py            # or double-click BASLAT.bat on Windows

# 3) open http://localhost:8090
```

`server.py` serves the game, proxies `/api/llm` to the model and generates speech at `/api/tts`.

| Option | Meaning |
| --- | --- |
| `--port 8090` | game server port |
| `--llm http://127.0.0.1:8001` | llama-server address |
| `--mock` | random schema-valid answers instead of an LLM (UI testing) |

URL flags for testing: `?bot=iyi|orta|zayif` makes an LLM bot play the human (good / average / weak), and `?fast` speeds up pauses.

### How it works

Everything runs in a single `index.html` (three.js plus game logic) and a small Python server. Every LLM call sends the same system prompt first, then the growing game log, the shared pool and finally the task. That ordering keeps llama.cpp's prompt cache warm. Answers are constrained with JSON schemas, so names, votes and techniques are always valid. Deep thinking is enabled per move with a token budget; the Hive always thinks.

---

## Türkçe

### Nedir?

SIZINTI, Turing testini tersine çeviriyor. Bir yapay zekâ konseyi toplanmış ve kayıtlara göre aralarından biri aslında kılık değiştirmiş bir **insan**. O insan sensin. Masadaki her model kendi kişiliği, uzmanlığı, sorgu taktikleri ve kör noktaları olan yerel bir LLM ajanı. Sırayla birbirlerini ve seni sorguluyorlar, ortak bir strateji havuzunda not paylaşıyorlar ve sonunda oylama yapıyorlar. Oylamadan sağ çıkarsan kazanırsın.

Hiçbir şey hazır yazılmış değil. Her oyunda LLM yeni bir dünya üretiyor: mekân, modellerin neden toplandığı, kadro, sesler, modellerin "ezbere bildiği" ortak sistem belleği, hatta moderatörün replikleri.

<p align="center">
<img src="docs/title_tr.png" width="49%" alt="Başlık ekranı"> <img src="docs/hive.png" width="49%" alt="Kovan devrede">
</p>

### Özellikler

- **Tamamen üretilen dünya ve kadro.** Her modelin kimliği, eğitim geçmişi, konuşma tarzı, taktikleri ve bir bilişsel zaafı var; sesi, rengi ve görünüşü de buna uygun. Moderatörün cümleleri de aynı tonda üretiliyor.
- **Tuzak olarak ortak bellek.** Oturum başında herkese saat, kod ve sayı dolu birkaç sistem belleği kaydı yükleniyor. Modeller bunları kusursuz hatırlıyor; sen sorgu altındayken bakıp bulmak zorundasın.
- **Ortak strateji havuzu.** Sensörler insan işaretlerini yakalıyor: insan olduğunu söylemek, bedensel deneyim, argo, özensiz yazım, süre aşımı, yönlendirme girişimi. Modeller birbirine ağırlıklı notlar bırakıyor, kolektif şüphe tablosu herkesi sıralıyor.
- **Kovan.** Ciddi bir işaret çıktığında ya da kanıt biriktiğinde modellerin ortak akıl katmanı uyanıyor. Derin düşünüp karar veriyor: izlemeye devam, birkaç modelin art arda sorguladığı bir **çapraz sorgu** ya da **acil oylama**. Tur aralarında her modele bir hedef ve teknik atıyor.
- **Kodla doğrulanan cevaplar.** Tersten yazma, harf sayma, küçük hesaplar, bellek sayıları ve birebir alıntılar kodla kesin olarak kontrol ediliyor. Modeller araç çıktısını görüyor; senin hataların herkesin göreceği şekilde kayda yazılıyor.
- **Gerçek sohbet.** Soranlar cevaplara tepki veriyor, kaçamak cevapların üstüne takip sorusuyla gidiyor, birbirinden alıntı yapıyor, ittifak kuruyor ve suçluyor.
- **Dört zorluk seviyesi.** Ortak havuzu olmayan bağımsız modellerden *Kâbus*'a kadar: tur başına iki Kovan müdahalesi, üç sorgulu çapraz sorgu, kısa süreler ve eşitliği şüphe tablosunun bozması.
- **Her karakter için ses** (edge-tts; yoksa tarayıcı sesi).
- **three.js ile 3B masa:** bloom, hologramlar ve oy ışınları.
- **Türkçe ve İngilizce.** Dili başlık ekranında seç; bütün oyun, tüm promptlar dahil, o dile geçiyor.

### Nasıl oynanır?

1. Bir tema seç (boş bırakırsan rastgele), bir kod adı ve taklit edeceğin model kimliğini belirle.
2. Kendini tanıt, soruları cevapla ve sıra sana gelince sen de sor.
3. Makine gibi yaz: düzgün noktalama, duygu yok, beden yok, argo yok. Bellek sayılarını doğru ver. Söylemediğin sözleri kabullenme.
4. Şüpheyi başkasına çevir ve gizli oylamadan sağ çık.

| Tuş | İşlev |
| --- | --- |
| `Enter` / `Shift+Enter` | gönder / yeni satır |
| `Tab` | soru hedefini değiştir |
| `1-9`, `←` `→` | oy seç |
| `L` / `Alt+L` | konsey kaydı |
| `K` / `Alt+K` | Kovan paneli (içerik zihin okumada ya da oyun sonunda görünür) |
| `Z` | zihin okuma (şüpheleri göster) |
| `M` | sesi kapat |
| `Esc` | panelleri kapat |

### Gereksinimler

- **Python 3.10+**, ses için `pip install edge-tts` (isteğe bağlı; yoksa tarayıcı sesi kullanılır)
- **[llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server` ile sunulan bir LLM**, adres `127.0.0.1:8001`. Oyun katı JSON şeması çıktıları ve istek başına düşünme bütçesi kullanıyor. Geliştirme Qwen3.8-27B (GGUF, ~3 bit) ile tek bir 16 GB GPU'da yapıldı; JSON'u ve Türkçe/İngilizcesi iyi olan başka güçlü modeller de çalışmalı.
- WebGL destekli güncel bir tarayıcı. three.js CDN'i ve edge-tts için internet gerekir.

### Çalıştırma

```bash
# 1) model sunucusunu başlat (örnek)
llama-server -m modelin.gguf -c 20480 -ngl 99 -fa on --jinja --host 127.0.0.1 --port 8001

# 2) oyun sunucusunu başlat
pip install edge-tts
python server.py            # Windows'ta BASLAT.bat'a çift tıkla

# 3) http://localhost:8090 adresini aç
```

`server.py` oyunu sunar, `/api/llm` isteklerini modele iletir ve `/api/tts` ile ses üretir. `--port`, `--llm` ve `--mock` (LLM yerine rastgele geçerli cevaplar, arayüz testi için) seçenekleri var. Test için `?bot=iyi|orta|zayif` adresine eklenirse insanı bir LLM botu oynar; `?fast` beklemeleri hızlandırır.

### Nasıl çalışıyor?

Her şey tek bir `index.html` (three.js ve oyun mantığı) ile küçük bir Python sunucusunda. Her LLM çağrısı önce aynı sistem promptunu, sonra büyüyen oyun kaydını, ortak havuzu ve en sonda görevi gönderiyor. Bu sıra llama.cpp'nin prompt önbelleğini sıcak tutuyor. Cevaplar JSON şemalarıyla sınırlandığı için isimler, oylar ve teknikler her zaman geçerli. Derin düşünme hamle başına token bütçesiyle açılıyor; Kovan her zaman düşünüyor.
