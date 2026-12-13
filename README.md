# Bayp- — вертикальные мультики (720×1280)

Код и материалы мультиков: пельмень, «Снеговик» и «Варенье».

## Готовые видео — `videos/`
| Файл | Что это |
|---|---|
| `Pelmen remeyk.mp4` | ремейк ролика про Лёшу-пельменя |
| `Snegovik chast 1.mp4` | «Снеговик», часть 1 |
| `Snegovik chast 2.mp4` | «Снеговик», часть 2 (начинается с «Вы выбрали — стоять») |
| `Varenye chast 1.mp4` | «Варенье», часть 1 (концовка «Старый скис. Молодой — завтра», выбор: разбить банку / ждать до утра) |

Превью и листы персонажей лежат в `previews/`.

## Исходники
- `tools/` — ремейк пельменя и общие функции (субтитры, таймер, снег, цветокор). Звук берётся из `src/audio.m4a`.
- `ep2/` — «Снеговик»: персонажи (`chars.py`), фоны (`bgs.py`, svg/png), часть 1 (`render2.py`), часть 2 (`render_ep2.py`), превью (`thumb*.py`), озвучка.
- `ep3/` — «Варенье»: фоны кухни и погреба (`bgs3.py`), Баба Нюра и Миша (`cast3.py`), банки, дед, Погребница (`art3.py`), рендер (`render_ep3.py`), превью (`thumb3.py`). `voice7.wav` — финальная озвучка: начало из `voice.mp3` + концовка `end7.mp3`.
- `st/` — референсы стиля «Сторожки», `ep2/chars.py` берёт из них части лиц.

Озвучка: ElevenLabs, голос Сергей (`XuEV9VY3VUASYgJVNBh0`), без питча и фоновой музыки, только loudnorm.

## Как собрать
Нужны Python 3 (opencv-python, numpy, cairosvg, Pillow), ffmpeg, rsvg-convert и шрифт Inter Display Black (`/usr/share/fonts/opentype/inter/`).

```bash
cd ep3
python3 render_ep3.py still 47          # кадр на 47-й секунде → ep3/fr/
python3 render_ep3.py scene 0           # одна сцена → ep3/out/
```
Готовое видео: склеить сцены из `out/` через `list.txt` (`ffmpeg -f concat … -c copy`) и наложить голос (`loudnorm=I=-15`).
