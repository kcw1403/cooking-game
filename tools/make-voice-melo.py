"""음성 mp3 만들기 (MeloTTS 한국어, 무료). docs/음성문장.txt에서 아직 mp3가 없는 문장만 만들고 voice/list.js와 아홉 화면의 목록 버전을 다시 씁니다.

- 새 문장은 이 도구로 만듭니다. 기기 음성은 쓰지 않으므로 mp3가 없는 문장은 소리가 나지 않습니다. 이미 있는 mp3(선히 음성)는 건드리지 않습니다.
- 모델: myshell-ai/MeloTTS-Korean (MIT). 처음 실행할 때 Hugging Face에서 모델을 받습니다(약 700MB).
- 준비 (Python 3.11, ffmpeg):
    git clone https://github.com/myshell-ai/MeloTTS
    pip install "torch==2.2.2" "torchaudio==2.2.2" "numpy<2" "setuptools<70" transformers==4.27.4 cached_path txtsplit num2words==0.5.12 \\
      jamo==0.4.1 g2pkk anyascii==0.3.2 librosa==0.9.1 unidecode==1.3.7 pydub loguru tqdm soundfile python-mecab-ko g2p_en==2.1.0 inflect==7.0.0
- 실행 (저장소 폴더에서): python tools/make-voice-melo.py <MeloTTS 폴더> [--redo mp3이름:seed ...]
  발음이 이상한 문장은 --redo로 seed를 바꿔 다시 만듭니다.
- 중국어: python tools/make-voice-melo.py <MeloTTS 폴더> --zh [--redo ...]. docs/음성문장-중국어.txt로 voice/zh/를 만듭니다.
  모델은 myshell-ai/MeloTTS-Chinese (MIT)이고, pip install pypinyin jieba cn2an이 더 필요합니다.
"""
import hashlib
import re
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICE = ROOT / 'voice'
SPEED = 0.95      # 빠르기
LOUD = -19.7      # 기존 선히 mp3의 음량 (LUFS, 4초로 채워서 잰 값)


ZH = '--zh' in sys.argv


def load_model(src):
    """한국어(또는 중국어)만 쓰므로 다른 언어 모듈과 영어 사전은 빈 것으로 바꿔 설치할 것을 줄임"""
    sys.path.insert(0, src)
    import nltk
    import nltk.corpus
    nltk.download = lambda *a, **k: True
    nltk.corpus.cmudict = type('D', (), {'dict': staticmethod(dict)})
    langs = ['japanese', 'korean', 'english', 'french', 'spanish'] if ZH else ['chinese', 'japanese', 'english', 'chinese_mix', 'french', 'spanish']
    for m in langs + (['japanese_bert'] if ZH else ['chinese_bert']) + ['english_bert', 'spanish_bert', 'french_bert']:
        x = types.ModuleType('melo.text.' + m)
        x.get_bert_feature = x.distribute_phone = None
        x.g2p = lambda *a, **k: ([], [], [])
        sys.modules['melo.text.' + m] = x
    import melo.text
    for m in langs:
        setattr(melo.text, m, sys.modules['melo.text.' + m])
    from melo.api import TTS
    return TTS(language='ZH' if ZH else 'KR', device='cpu')


def loudness(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'apad=whole_dur=4,ebur128', '-f', 'null', '-'], capture_output=True, text=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


LEADS = ['，我们一起来说，', '，这个就是', '，大家来看看，', '，我最喜欢']


def lead_cut(tts, text, out, lead):
    """중국어는 말머리의 첫소리가 흐려져서(苹果가 凝固처럼 들림) 앞에 다른 말을 붙여 만든 뒤,
    모델이 정한 글자 길이를 보고 그 앞말만 잘라 냄"""
    import soundfile as sf
    from melo.text.chinese import g2p, text_normalize
    dur, infer = [], tts.model.infer

    def spy(*a, **k):
        r = infer(*a, **k)
        dur.append(r[1][0, 0].sum(0).tolist())      # 소리 조각마다 몇 칸인지
        return r
    tts.model.infer = spy
    try:
        tts.tts_to_file(lead + text, 1, out, speed=0.88, quiet=True, noise_scale_w=0.5)
    finally:
        tts.model.infer = infer
    y, sr = sf.read(out)
    n = len([p for p in g2p(text_normalize(lead))[0] if p != '_'])      # 앞말의 소리 조각 수
    y = y[int(sum(dur[0][:2 * (n + 1) + 1]) * tts.hps.data.hop_length):]      # 조각 사이마다 빈 칸이 하나씩 있음
    k = sr // 200
    y[:k] *= [i / k for i in range(k)]
    sf.write(out, y, sr)


def make(tts, text, out, seed):
    import torch
    torch.manual_seed(seed)
    cut = 'silenceremove=start_periods=1:start_threshold=-45dB'
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / 'a.wav', Path(d) / 'b.wav'
        if ZH:
            lead_cut(tts, text, str(a), LEADS[seed % len(LEADS)])
        else:
            tts.tts_to_file(text, 0, str(a), speed=SPEED, quiet=True, noise_scale_w=0.5)
        # 앞뒤 무음을 자르고 앞 0.15초, 뒤 0.3초만 남김
        ff('-i', a, '-af', f'{cut},areverse,{cut},areverse,adelay=150:all=1,apad=pad_dur=0.3', '-ar', 24000, '-ac', 1, b)
        ff('-i', b, '-af', f'volume={LOUD - loudness(b):.1f}dB,alimiter=limit=0.9:level=0', '-b:a', '48k', out)


def main():
    redo = dict(x.split(':') for x in sys.argv[3:] if ':' in x) if '--redo' in sys.argv else {}
    global VOICE
    if ZH:
        VOICE = ROOT / 'voice/zh'
        VOICE.mkdir(exist_ok=True)
    rows = [l.split('\t')[:2] for l in (ROOT / ('docs/음성문장-중국어.txt' if ZH else 'docs/음성문장.txt')).read_text(encoding='utf-8').splitlines() if l and not l.startswith('#')]
    todo = [(h, t) for h, t in rows if h in redo or not (VOICE / f'{h}.mp3').exists()]
    if todo:
        tts = load_model(sys.argv[1])
        for i, (h, t) in enumerate(todo, 1):
            make(tts, t, VOICE / f'{h}.mp3', int(redo.get(h, 7)))
            print(f'[{i}/{len(todo)}] {h} {t}', flush=True)
    # voice/list.js 다시 쓰기: 머리말은 그대로 두고 mp3가 있는 문장만 넣음 (make-voice.ps1과 같은 형식)
    f = VOICE / 'list.js'
    head = '// 중국어 음성 목록 (tools/make-voice-melo.py --zh가 만듦. 직접 고치지 않습니다)\n' if ZH else f.read_text(encoding='utf-8').split('window.VOICE_FILES')[0]
    esc = lambda t: t.replace('\\', '\\\\').replace("'", "\\'")
    lines = [f"  '{h}': '{esc(t)}'," for h, t in rows if (VOICE / f'{h}.mp3').exists()]
    f.write_text(head + 'window.VOICE_FILES = {\n' + '\n'.join(lines) + '\n};\n', encoding='utf-8')
    # 같은 이름의 mp3를 다시 만들었으면, 기기에 받아 둔 예전 mp3를 버리게 sw.js의 VOICE_VER를 올림
    if redo:
        w = ROOT / 'sw.js'
        w.write_text(re.sub(r'VOICE_VER = (\d+)', lambda m: f'VOICE_VER = {int(m[1]) + 1}', w.read_text(encoding='utf-8')), encoding='utf-8')
        ver = re.search(r'VOICE_VER = (\d+)', w.read_text(encoding='utf-8'))[1]
        w = ROOT / 'settings.html'
        w.write_bytes(re.sub(rb"VOICE_CACHE = 'voice-\d+'", f"VOICE_CACHE = 'voice-{ver}'".encode(), w.read_bytes()))
    # 배포한 뒤 브라우저가 예전 목록을 쓰지 않게, 아홉 화면의 목록 주소에 목록 내용으로 만든 버전을 붙임
    # 중국어 번역표(lang/)와 중국어 목록도 내용이 바뀌면 주소가 바뀌게 함
    sign = lambda *p: hashlib.md5(b''.join((ROOT / x).read_bytes() for x in p if (ROOT / x).exists())).hexdigest()[:8]
    vers = {rb'voice/list\.js': sign('voice/list.js'), rb'lang/lang\.js': sign('lang/lang.js', 'lang/zh.js', 'voice/zh/list.js')}
    for g in ['index', 'cooking', 'hangul', 'numbers', 'coloring', 'think', 'icecream', 'handwash', 'toothbrush', 'settings']:
        h = ROOT / f'{g}.html'
        t = h.read_bytes()
        for k, v in vers.items():
            t = re.sub(k + rb'(\?v=\w+)?"', k.replace(b'\\', b'') + f'?v={v}"'.encode(), t)
        h.write_bytes(t)
    print(f'끝: 새로 만듦 {len(todo)}, 목록 {len(lines)} / 문장 {len(rows)}')


if __name__ == '__main__':
    main()
