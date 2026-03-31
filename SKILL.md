---
name: mozart
description: >
  Генерация музыкальных семплов через MusicGen Large или Stable Audio Open и отправка в Telegram.
  Активируется когда сообщение начинается со слова Моцарт (или Mozart).
  Всё что идёт после — промпт для генерации.
  Примеры - Моцарт тёмный бас 140bpm trap или Mozart dark pad cinematic minor.
  Генерирует WAV файл и отправляет его напрямую в чат.
---

# Mozart Skill

Генерирует аудио семплы и отправляет в Telegram.

## Движки

**MusicGen Large** — для полных треков, атмосферных паттернов, когда нужен ритм:
```bash
python3 /home/tunnel/.npm-global/lib/node_modules/openclaw/skills/mozart/scripts/generate.py \
  "<промпт>" [длительность_сек]
```

**Stable Audio Open** — для изолированных инструментов (бас, пады, струнные) без ритм-секции:
```bash
python3 /home/tunnel/.npm-global/lib/node_modules/openclaw/skills/mozart/scripts/generate_stable.py \
  "<промпт>" [длительность_сек] ["<negative_prompt>"]
```

## Выбор движка

Пользователь управляет явно через ключевое слово после "Моцарт":

- **"Моцарт stable [промпт]"** → Stable Audio Open
- **"Моцарт large [промпт]"** → MusicGen Large
- **"Моцарт [промпт]"** без ключевого слова → Stable Audio (по умолчанию)

Примеры:
- `Моцарт stable clean bass loop 174bpm F minor` → Stable Audio
- `Моцарт large dark atmospheric pad cinematic` → MusicGen Large
- `Моцарт neurofunk bass 174bpm` → Stable Audio (по умолчанию)

## Параметры

- Промпт на английском (лучше работает)
- Длительность: 5-30 сек (по умолчанию 10)
- Для Stable Audio можно передать negative_prompt (по умолчанию "drums percussion beats low quality noise")

## Важно

- Генерация занимает 30-90 сек — предупреди пользователя
- Файл отправляется в Telegram автоматически
- После отправки напиши что семпл готов
