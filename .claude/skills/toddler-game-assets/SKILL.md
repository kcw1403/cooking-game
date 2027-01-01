---
name: toddler-game-assets
description: 유아용 웹게임의 그림을 이미지 생성 AI(ChatGPT, Midjourney 등)로 만들어 PNG/WebP 에셋으로 관리하는 규칙. 캐릭터·소품·아이콘·배경 그림이 필요하다고 하거나, 이미지 생성 프롬프트를 달라고 하거나, assets/raw에 그림을 넣었다고 하거나, 누끼·크기 맞추기·압축, 그림을 눌렀을 때의 젤리 바운스와 효과음을 넣을 때 사용한다.
---

# 유아용 게임 에셋: 이미지 AI로 만들고 관리하기

Claude는 그림을 그리지 않는다. **프롬프트를 만들고, 사람이 이미지 AI에서 받아 온 그림을 다듬어 게임에 넣는다.**

```text
필요한 그림 이름 → ① 영문 프롬프트 → (사람) 이미지 AI에서 생성·다운로드
→ ② assets/raw/에 저장 → ③ npm run assets → ④ 게임 화면에 연결
```

## 하지 않는 것

- **SVG 코드로 그림을 그리지 않는다.** CSS 도형이나 Canvas 도형으로 대신 그리지도 않는다.
- 그림이 아직 없으면 비슷하게 그려 채우지 말고, 프롬프트를 주고 그림을 기다린다. 그동안 자리가 필요하면 단색 상자에 이름만 적는다.
- 이미지 AI로 만들지 않은 그림을 만들었다고 말하지 않는다.
- 실제 작품의 캐릭터(예: 영화나 게임의 주인공)를 만들어 달라는 프롬프트는 쓰지 않는다. 그림체만 참고한다.

## 1. 이미지 생성 프롬프트

사용자가 캐릭터, 사물, 배경 이름을 말하면 **바로 붙여넣을 수 있는 영문 프롬프트**를 만들어 준다.

### 1.1 고정 문구

모든 프롬프트에 글자 그대로 넣는다. 사용자가 다른 그림체를 정하면 `STYLE`만 바꾸고, 그 뒤로는 모든 그림에 같은 것을 쓴다.

```text
STYLE  = Cute 3D clay render style, soft rounded edges, children's book illustration, pastel warm color palette, Pixar and Nintendo inspired
CUTOUT = isolated on a solid pure white background, no drop shadow on background
```

`CUTOUT`은 캐릭터, 소품, 아이콘에 **반드시** 넣는다. 배경 그림에는 넣지 않는다.

### 1.2 종류별 틀

`[ ]` 안만 채운다.

**캐릭터 (char)**

```text
A single [색과 특징] [동물/인물] character, [표정], [자세], full body, front view, centered, simple clean silhouette, large friendly eyes.
Cute 3D clay render style, soft rounded edges, children's book illustration, pastel warm color palette, Pixar and Nintendo inspired.
Soft light from the upper left. The whole body is inside the frame with generous empty margin on every side.
isolated on a solid pure white background, no drop shadow on background, no floor, no props, no text, no watermark. Square 1:1.
```

**소품, 아이콘 (item, icon)**

```text
A single [색과 특징] [사물], three-quarter view, centered, chunky toy-like proportions, instantly recognizable at small size.
Cute 3D clay render style, soft rounded edges, children's book illustration, pastel warm color palette, Pixar and Nintendo inspired.
Soft light from the upper left. The whole object is inside the frame with generous empty margin on every side.
isolated on a solid pure white background, no drop shadow on background, no hands, no extra objects, no text, no watermark. Square 1:1.
```

**배경 (bg)**

```text
A cozy [장소] background for a toddler game, [있어야 할 것 2~3가지], wide shot, eye level.
Cute 3D clay render style, soft rounded edges, children's book illustration, pastel warm color palette, Pixar and Nintendo inspired.
Low contrast and softly blurred details, large empty area in the center and lower third for game objects, no characters, no text, no watermark. Wide 16:9.
```

### 1.3 흰 배경과 붙는 것 피하기

흰 토끼, 달걀, 우유처럼 **흰 것**은 흰 배경과 함께 지워진다. 색을 이렇게 바꿔 적는다.

- `white rabbit` → `warm cream beige rabbit with clearly visible soft tan shading along the whole outline`
- 유리, 물, 비눗방울은 비쳐서 누끼가 안 된다. `opaque pastel blue`처럼 불투명하게 적는다.

### 1.4 그림체를 똑같이 유지하기

1. 첫 캐릭터 하나를 여러 번 만들어 마음에 드는 것을 **기준 그림**으로 정한다.
2. 다음 그림부터 기준 그림을 함께 올리고 첫 줄에 `Match the exact style, lighting, material and proportions of the reference image.`를 붙인다.
3. 같은 캐릭터의 표정을 바꿀 때는 `Same character as the reference image. Change only the expression to [표정].`이라고 적는다.
4. ChatGPT는 한 대화에서 이어서 만든다. Midjourney는 프롬프트 끝에 `--ar 1:1`(배경은 `--ar 16:9`)을 붙이고, 기준 그림은 스타일 참조로 넣는다. 옵션 이름은 버전마다 바뀌므로 안 되면 공식 문서를 확인한다.

### 1.5 답하는 형식

그림 하나마다 아래 네 가지를 준다. 여러 개를 말하면 표로 목록을 먼저 보여 주고 프롬프트를 차례로 쓴다.

1. 그림 이름과 종류
2. 영문 프롬프트 (코드 블록 하나, 고정 문구 포함)
3. 저장할 파일 이름: `assets/raw/char-rabbit.png`
4. 골라야 할 점 한 줄 (예: "귀 끝까지 다 나온 것, 발밑에 그림자가 없는 것을 고르세요")

**예: "웃는 토끼 캐릭터"**

```text
A single warm cream beige baby rabbit character with clearly visible soft tan shading along the whole outline, big happy smile, standing and waving one paw, full body, front view, centered, simple clean silhouette, large friendly eyes.
Cute 3D clay render style, soft rounded edges, children's book illustration, pastel warm color palette, Pixar and Nintendo inspired.
Soft light from the upper left. The whole body is inside the frame with generous empty margin on every side.
isolated on a solid pure white background, no drop shadow on background, no floor, no props, no text, no watermark. Square 1:1.
```

저장: `assets/raw/char-rabbit.png`

## 2. 폴더와 규격

```text
assets/raw/                  원본. 이미지 AI에서 받은 그대로 (고치지 않음)
  options.json               그림마다 다르게 할 설정 (없어도 됨)
public/assets/images/        게임용. 스크립트가 만듦 (직접 고치지 않음)
  char-rabbit.webp, .png
  manifest.js                그림 목록과 크기
public/assets/toddler-assets.js   화면 연결 코드
scripts/process-assets.js    후처리 스크립트
```

**이름**: `<종류>-<영어 이름>`. 소문자, 숫자, `-`만 쓴다. 표정은 뒤에 붙인다 (`char-rabbit-happy`).

| 종류 | 쓰는 곳 | 원본 크기 | 게임용 크기 | WebP 한도 |
|---|---|---|---|---|
| `icon` | 버튼, 작은 표시 | 1024×1024 | 긴 변 256 | 25KB |
| `item` | 음식, 장난감, 도구 | 1024×1024 | 긴 변 384 | 50KB |
| `char` | 캐릭터 | 1024×1024 이상 | 긴 변 512 | 80KB |
| `bg` | 배경 | 너비 1920 이상 | 1920×1080 | 300KB |

- 여백을 자르므로 정사각형이 아니라 **긴 변**이 이 크기가 된다.
- 화면에 보이는 크기의 2배가 기준이다. 더 크게 보이는 그림만 크기를 올린다.
- **WebP**를 먼저 쓴다(품질 86). **PNG**는 WebP를 못 읽을 때를 위한 것이다. 배경은 PNG가 너무 커서 JPG로 둔다.
- 한 화면의 그림은 모두 합해 1MB를 넘기지 않는다.

## 3. 후처리 스크립트

사용자가 `assets/raw/`에 그림을 넣었다고 하면 이름을 확인하고 바로 실행한다.

```bash
npm install                      # 처음 한 번 (sharp)
npm run assets                   # 새로 넣거나 바뀐 것만
npm run assets -- --force        # 모두 다시
npm run assets -- char-rabbit    # 하나만
```

하는 일: 흰 배경 지우기 → 여백 자르기 → 크기 맞추기 → WebP·PNG 저장 → `manifest.js` 쓰기. 원본은 그대로 둔다. 이미 투명 배경인 그림은 지우기를 건너뛴다.

받은 파일 이름이 `ChatGPT Image …png`이면 그림을 열어 보고 규칙에 맞는 이름으로 바꾼 뒤 실행한다.

### 경고가 나왔을 때

`assets/raw/options.json`에 그림마다 적는다.

```json
{ "item-donut": { "holes": true }, "char-sheep": { "white": 250 }, "bg-forest": { "quality": 75 } }
```

| 증상 | 할 일 |
|---|---|
| 도넛 구멍, 팔과 몸 사이가 하얗게 남음 | `"holes": true`. 단, 눈의 흰자와 이빨도 함께 지워지므로 얼굴이 있는 그림은 다시 생성한다 |
| 밝은 캐릭터의 몸이 지워짐 | `"white"`를 248~252로 올림. 그래도 안 되면 1.3처럼 색을 바꿔 다시 생성 |
| 배경이 회색빛이라 안 지워짐 | `"white"`를 225~235로 내림 |
| 발밑에 그림자가 남음 | 설정으로 못 고친다. 프롬프트의 `no drop shadow on background`를 확인하고 다시 생성 |
| 가장자리가 흰색이 아니라고 나옴 | 그림이 화면 끝에서 잘렸다. 여백이 있는 그림으로 다시 생성 |

**실행한 뒤에는 결과를 꼭 눈으로 본다.** 진한 색 배경 위에 올려 흰 테두리, 지워진 곳, 남은 그림자가 없는지 확인한다.

## 4. 화면에 연결하기

`public/assets/toddler-assets.js`가 터치 영역, 젤리 바운스, 효과음을 모두 맡는다. 놀이마다 새로 만들지 않는다.

- **터치 영역**: 여백을 자른 실제 그림 크기의 1.2배, 최소 80px. 이웃과 겹치지 않게 놓는다.
- **젤리 바운스**: 바닥을 기준으로 눌렸다가 위로 튀고 0.52초 뒤 원래대로. 연달아 눌러도 처음부터 다시 튄다.
- **효과음**: Web Audio API로 만든다(사인파, 트라이앵글파). `jelly` 누를 때, `good` 맞혔을 때(도-미-솔), `retry` 다시 해 볼 때.
- **대기 동작**: `breathe`(숨쉬기), `float`(둥실거림), `none`.

### HTML

```html
<script src="public/assets/images/manifest.js"></script>
<script src="public/assets/toddler-assets.js"></script>
<div id="stage"></div>
<script>
  const rabbit = ToddlerAssets.create('char-rabbit', { size: 260, label: '토끼', onTap: () => console.log('토끼를 눌렀어요') });
  document.getElementById('stage').append(rabbit);
  // 맞혔을 때 소리: ToddlerAssets.sound('good')
</script>
```

### Canvas

```html
<canvas id="game" width="1024" height="768"></canvas>
<script>
  (async () => {
    const canvas = document.getElementById('game'), c = canvas.getContext('2d');
    const sprites = [await ToddlerAssets.sprite('char-rabbit', { x: 300, y: 400, size: 260 }), await ToddlerAssets.sprite('item-donut', { x: 700, y: 400, size: 200, tap: 'good' })];
    ToddlerAssets.listen(canvas, sprites);   // 누르면 맨 위의 그림이 반응
    (function loop() { c.clearRect(0, 0, 1024, 768); sprites.forEach(s => s.draw(c)); requestAnimationFrame(loop); })();
  })();
</script>
```

배경은 CSS로 넣는다: `background: url(public/assets/images/bg-kitchen.webp) center / cover`.

다른 프로젝트에서 쓸 때는 `scripts/process-assets.js`, `public/assets/toddler-assets.js`, `package.json`의 `assets` 명령과 `sharp`를 함께 옮긴다.

## 5. 기존 놀이와 함께 쓸 때 (`cooking-game`)

- 기존 놀이의 그림은 SVG(`svg-3d-style`)와 Fluent Emoji(`img/fluent/`)다. **한 화면에 두 그림체를 섞지 않는다.** 바꿀 때는 그 화면의 그림을 한꺼번에 바꾼다.
- 말하는 음성은 `voice/`의 mp3를 그대로 쓴다.
- 이 저장소는 공개다. 아이 사진이나 이름이 들어간 그림을 `assets/raw/`에 넣지 않는다.
- 이미지 AI의 이용 약관에서 만든 그림을 써도 되는지 사용자가 확인한다.

## 6. 마치기 전 확인

- [ ] 프롬프트에 고정 문구(STYLE, 배경이 아니면 CUTOUT)가 그대로 들어 있다
- [ ] 기준 그림과 나란히 놓았을 때 재질, 빛, 비율이 같다
- [ ] 진한 배경 위에서 흰 테두리와 그림자가 없다
- [ ] 실제 크기로 보아도 무엇인지 바로 알 수 있다
- [ ] 누르면 바로 튀고 소리가 나며, 빠르게 눌러도 원래 크기로 돌아온다
- [ ] 콘솔 오류가 없고, WebP가 한도 안이다
