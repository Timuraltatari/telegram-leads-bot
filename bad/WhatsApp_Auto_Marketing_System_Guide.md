# WhatsApp Автоматизированная система сбора баз и маркетинга
## Полная инструкция для Бали (и других локаций)

---

## 📋 Оглавление
1. [Архитектура системы](#архитектура)
2. [Источники данных](#источники-данных)
3. [Сбор контактов](#сбор-контактов)
4. [ИИ классификация](#классификация)
5. [WhatsApp рассылка](#whatsapp-рассылка)
6. [CRM отслеживание](#crm)
7. [Легальные вопросы](#легально)
8. [Примеры кода](#код)

---

## Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                    СИСТЕМА АВТОМАТИЗАЦИИ                    │
└─────────────────────────────────────────────────────────────┘

    ↓ ШАГ 1: СБОР ДАННЫХ
┌──────────────────────────────────────────────────────────────┐
│  Источники:                                                  │
│  • Google Maps API (рестораны, отели, бизнесы)             │
│  • Google Search (поиск по ключевым словам)                 │
│  • Instagram парсинг (блогеры, туристы, локальные бизнесы)  │
│  • Facebook парсинг (группы Bali, бизнес-страницы)         │
│  • WiFi сниффинг (MAC адреса → контакты через геолокацию)   │
│  → Результат: RAW контакты (номера, имена, ссылки)          │
└──────────────────────────────────────────────────────────────┘

    ↓ ШАГ 2: ОЧИСТКА И НОРМАЛИЗАЦИЯ
┌──────────────────────────────────────────────────────────────┐
│  Фильтрация:                                                 │
│  • Удалить дубликаты                                        │
│  • Валидировать номера WhatsApp                             │
│  • Удалить мёртвые номера                                   │
│  • Исправить формат телефона (+62...)                       │
│  → Результат: ЧИСТАЯ база номеров WhatsApp                  │
└──────────────────────────────────────────────────────────────┘

    ↓ ШАГ 3: ИИ КЛАССИФИКАЦИЯ
┌──────────────────────────────────────────────────────────────┐
│  Анализ профилей:                                            │
│  • Бизнес (ресторан, отель, тур) → ТАРGET                   │
│  • Турист (выглядит как путешественник) → CUSTOMER          │
│  • Неклассифицированный → UNKNOWN                           │
│  Методы:                                                     │
│  • Анализ Instagram страницы (bio, посты, хэштеги)          │
│  • Google Maps категория (Restaurants, Hotels и т.д.)        │
│  • NLP анализ имени и описания                               │
│  → Результат: БД с меткой типа клиента                      │
└──────────────────────────────────────────────────────────────┘

    ↓ ШАГ 4: ПЕРСОНАЛИЗИРОВАННАЯ РАССЫЛКА
┌──────────────────────────────────────────────────────────────┐
│  ЕСЛИ Тип = БИЗНЕС (Ресторан/Отель):                        │
│  ├─ Сообщение 1: "Привет [Название]! WhatsApp бот для       │
│  │  вашего бизнеса — принимай заказы 24/7"                  │
│  ├─ Сообщение 2: Примеры (скриншот бота)                   │
│  ├─ Сообщение 3: Цена + бонус                               │
│  └─ Действие: Ссылка на сайт / Кнопка "Узнать больше"       │
│                                                              │
│  ЕСЛИ Тип = ТУРИСТ:                                          │
│  ├─ Сообщение 1: "🍽️ Привет! Вот топ-блюдо дня!"          │
│  ├─ Сообщение 2: Красивое фото + описание + цена            │
│  ├─ Сообщение 3: "Закажи через бот → доставка за 30 мин"    │
│  └─ Действие: Кнопка "Заказать сейчас"                      │
│                                                              │
│  ЕСЛИ Тип = UNKNOWN:                                         │
│  └─ Сообщение: Универсальное (можешь быть кем угодно)       │
└──────────────────────────────────────────────────────────────┘

    ↓ ШАГ 5: ОТСЛЕЖИВАНИЕ В CRM
┌──────────────────────────────────────────────────────────────┐
│  Метрики:                                                    │
│  ✓ Доставлено: 1000                                          │
│  ✓ Прочитано: 450 (45%)                                      │
│  ✓ Кликнули: 120 (12%)                                       │
│  ✓ Написали ответ: 35 (3.5%)                                 │
│  ✓ Купили/Согласились: 8 (0.8%)                              │
│  → Результат: Панель аналитики + лиды для звонков           │
└──────────────────────────────────────────────────────────────┘

    ↓ ШАГ 6: ЦИКЛ ПОВТОРЯЕТСЯ
┌──────────────────────────────────────────────────────────────┐
│  Каждый день / неделю / месяц:                               │
│  1. ИИ находит новые контакты                                │
│  2. Классифицирует их                                        │
│  3. Отправляет персонализированные сообщения                 │
│  4. Собирает ответы и аналитику                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Источники данных

### 1. Google Maps API
**Что собираем:** Номера телефонов, названия, адреса ресторанов/отелей

```
Запрос: "Restaurants in Canggu Bali"
Ответ:
├─ Restaurant ABC
│  ├─ Phone: +62 812 1234 5678
│  ├─ Website: ...
│  ├─ Category: Restaurant
│  └─ Rating: 4.5⭐
├─ Restaurant XYZ
│  └─ Phone: +62 812 9876 5432
...
```

**Инструмент:** `googlemaps` Python библиотека
**Стоимость:** $7 за 1000 запросов (платный API)
**Как:** Ищешь по ключевым словам (restaurants, hotels, tour, bars)

---

### 2. Google Search парсинг
**Что собираем:** Результаты поиска + контакты

```
Запрос: "restaurant bali canggu whatsapp"
Результаты: страницы с контактами, телефонами, WhatsApp ссылками
```

**Инструмент:** `google-search-results` (serpapi) или `googlesearch-python`
**Стоимость:** Бесплатно (ограничено) или $50/месяц
**Как:** Парсишь первые 10-20 результатов, ищешь номера регулярными выражениями

---

### 3. Instagram парсинг
**Что собираем:** Номера из bio, контакты из DM, аудитория аккаунтов

```
Instagram профиль (example.com/balirestaurant):
├─ Bio: "🍽️ Restaurant • 📞 +62 812..."
├─ Follower count: 5000
├─ Последние посты: ...
└─ Комментарии (туристы из разных стран)
```

**Инструмент:** `instagrapi` (Python) или `instagram-scraper`
**Стоимость:** Бесплатно
**Важно:** Instagram часто блокирует скреперы → используй проксии/VPN

**Как парсить туристов из Instagram:**
1. Ищешь посты под популярными локациями (#CangguBali #SeminyakBali)
2. Берёшь комментарии (имена + иногда ссылки в профиль)
3. Заходишь в профили, ищешь WhatsApp ссылки или email в bio

---

### 4. Facebook парсинг
**Что собираем:** Группы "Bali Business", "Bali Expats", номера из постов

```
Facebook группа "Bali Business":
├─ Пост: "Ищу ресторан для корпоратива"
│  └─ Ответы: "Контакт: +62 812..."
├─ Пост: "Мой hostel открылся, приходите!"
│  └─ Комментарий: "WhatsApp: +62 812..."
```

**Инструмент:** `facebook-sdk` или просто собирать вручную из групп
**Стоимость:** Бесплатно (API платный, но с ограничениями)
**Как:** Джойнить группы → скроллить посты → ловить номера

---

### 5. WiFi сниффинг (MAC адреса)
**Что собираем:** MAC адреса устройств → конвертируем в контакты

⚠️ **ВАЖНО: Очень сложно и спорно легально!**

```
Теория:
1. Сниффишь WiFi трафик (программа типа Wireshark)
2. Видишь MAC адреса устройств вблизи (туристы с телефонами)
3. MAC → геолокация через API
4. Геолокация → соседние рестораны → их WhatsApp номера
5. Отправляешь рекламу

Проблема: GDPR, локальные законы, этика
```

**Рекомендация:** Это сложно реализовать легально. **Пропусти этот способ** в начале.

---

## Сбор контактов

### Вариант 1: Python + APIs (Автоматизация)

```python
# Установка библиотек
pip install google-search-results python-googlemaps instagrapi requests

# 1. Сбор из Google Maps
import googlemaps

gmaps = googlemaps.Client(key='YOUR_API_KEY')
places = gmaps.places_nearby(
    location=(8.6705, 115.2126),  # Canggu, Bali
    radius=5000,
    type='restaurant'
)

contacts = []
for place in places['results']:
    contact = {
        'name': place['name'],
        'phone': place.get('formatted_phone_number', ''),
        'type': 'restaurant',
        'source': 'google_maps'
    }
    contacts.append(contact)

# 2. Очистка и нормализация номеров
import re

def normalize_phone(phone):
    # +62 812 1234 5678 → +62 812 1234 5678
    if not phone:
        return None
    phone = re.sub(r'[^\d+]', '', phone)
    if phone.startswith('0'):
        phone = '+62' + phone[1:]
    if not phone.startswith('+62'):
        phone = '+62' + phone
    return phone

normalized = [normalize_phone(c['phone']) for c in contacts]

# 3. Валидация (проверка, что номер существует)
# Используешь Twilio API для проверки
from twilio.rest import Client

twilio_client = Client('ACCOUNT_SID', 'AUTH_TOKEN')
valid_contacts = []

for phone in normalized:
    try:
        lookup = twilio_client.lookups.phone_numbers(phone).fetch(
            type='carrier'
        )
        if lookup.carrier['type'] in ['mobile', 'fixed_voip']:
            valid_contacts.append(phone)
    except:
        pass  # Номер невалидный

# 4. Сохранение в БД
import sqlite3

conn = sqlite3.connect('contacts.db')
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY,
    phone TEXT UNIQUE,
    name TEXT,
    type TEXT,
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)''')

for contact in valid_contacts:
    try:
        cursor.execute('''INSERT INTO contacts (phone, name, type, source)
            VALUES (?, ?, ?, ?)''', 
            (contact, '', 'restaurant', 'google_maps'))
    except:
        pass  # Дубликат

conn.commit()
conn.close()

print(f"✅ Собрано {len(valid_contacts)} валидных контактов")
```

---

### Вариант 2: No-code (Использование готовых сервисов)

Если не хочешь писать код, есть сервисы для скреперинга:

1. **Hunter.io** — находит email'ы компаний
2. **Clearbit** — база данных компаний
3. **Apollo.io** — контакты B2B
4. **ZoomInfo** — контакты и информация

**Но:** Они дорогие и не специализируются на WhatsApp номерах.

**Лучше:** Ручной сбор из социальных сетей + автоматизация через Python.

---

## Классификация

### ИИ модель: определяем Тип контакта

```python
from transformers import pipeline
import requests

# Используем модель OpenAI или местный LLM
def classify_contact(profile_data):
    """
    Анализирует профиль и определяет:
    - BUSINESS: Ресторан, отель, тур, салон
    - TOURIST: Путешественник, в отпуске
    - UNKNOWN: Непонятно
    """
    
    # Собираем информацию о контакте
    text = f"""
    Имя: {profile_data['name']}
    Bio Instagram: {profile_data.get('instagram_bio', '')}
    Последний пост: {profile_data.get('last_post', '')}
    Категория Google Maps: {profile_data.get('category', '')}
    Описание: {profile_data.get('description', '')}
    """
    
    # Вариант 1: Используем OpenAI GPT
    import openai
    
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{
            "role": "user",
            "content": f"""Классифицируй этот контакт как:
            BUSINESS (бизнес, который может нужен WhatsApp бот)
            TOURIST (путешественник или турист)
            UNKNOWN (непонятно)
            
            Профиль:
            {text}
            
            Ответь ТОЛЬКО одним словом: BUSINESS, TOURIST или UNKNOWN"""
        }]
    )
    
    classification = response.choices[0].message['content'].strip()
    return classification

# Вариант 2: Локальный LLM (если не хочешь платить OpenAI)
# from transformers import pipeline
# classifier = pipeline("zero-shot-classification")
# result = classifier(text, ["Business", "Tourist"])

# Применяем ко всем контактам
import pandas as pd

contacts_df = pd.read_sql('SELECT * FROM contacts', conn)

contacts_df['type_ai'] = contacts_df.apply(
    lambda row: classify_contact({
        'name': row['name'],
        'instagram_bio': row.get('instagram_bio', ''),
        # ... другие поля
    }),
    axis=1
)

# Сохраняем результаты
contacts_df.to_sql('contacts_classified', conn, if_exists='replace')
```

---

## WhatsApp рассылка

### Этап 1: Подключение WhatsApp Business API

```python
from twilio.rest import Client

# Используем Twilio для отправки WhatsApp сообщений
account_sid = 'YOUR_ACCOUNT_SID'
auth_token = 'YOUR_AUTH_TOKEN'
client = Client(account_sid, auth_token)

def send_whatsapp_message(to_phone, message_text, media_url=None):
    """
    Отправляет WhatsApp сообщение
    to_phone: +62 812 1234 5678
    """
    
    message = client.messages.create(
        from_='whatsapp:+1234567890',  # Твой WhatsApp номер через Twilio
        to=f'whatsapp:{to_phone}',
        body=message_text,
        media_url=media_url if media_url else None
    )
    
    return message.sid

# Или используй WhatsApp Business API напрямую (дешевле)
import requests

def send_whatsapp_business(phone, message, image_url=None):
    """Отправка через WhatsApp Business API"""
    
    url = f"https://graph.instagram.com/v18.0/your_phone_id/messages"
    
    headers = {
        "Authorization": f"Bearer {WHATSAPP_API_TOKEN}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone.replace('+', ''),  # Только цифры
        "type": "text",
        "text": {"body": message}
    }
    
    if image_url:
        payload["type"] = "image"
        payload["image"] = {"link": image_url}
    
    response = requests.post(url, json=payload, headers=headers)
    return response.json()
```

### Этап 2: Персонализированные сообщения

```python
def create_message(contact_type, contact_data):
    """Создаёт персонализированное сообщение в зависимости от типа"""
    
    if contact_type == "BUSINESS":
        # Для ресторанов, отелей, бизнесов
        return f"""
🤖 Привет, {contact_data['name']}!

Я помогаю ресторанам и отелям Бали увеличить продажи через WhatsApp.

✨ Что даёт наш бот:
• Приём заказов 24/7
• Автоматические ответы на FAQ
• Интеграция с меню
• Аналитика продаж

💰 Стоимость: от $300/месяц

👇 Хочешь посмотреть примеры?
"""
        
    elif contact_type == "TOURIST":
        # Для туристов
        return f"""
🍽️ Привет! Вот топ-блюдо дня из {contact_data['restaurant_name']}:

🔥 {contact_data['dish_name']}
Цена: {contact_data['price']}
⭐ Рейтинг: {contact_data['rating']}/5

Закажи прямо в боте → доставка за 30 мин или забери в ресторане

👇 Заказать сейчас:
[КНОПКА]
"""
        
    else:
        # Универсальное сообщение
        return f"""
Привет, {contact_data['name']}!

Твой помощник на Бали 🏝️
Ресторан? Отель? Тур? Бот?

Напиши мне, чем я могу помочь!
"""

# Применяем ко всем контактам
for idx, row in contacts_df.iterrows():
    
    message = create_message(row['type_ai'], {
        'name': row['name'],
        'restaurant_name': row.get('restaurant_name', ''),
        'dish_name': 'Pad Thai',  # Подставляешь актуальное блюдо
        'price': '50,000 IDR',
        'rating': '4.8'
    })
    
    # Отправляем сообщение
    send_whatsapp_business(row['phone'], message)
    
    # Логируем
    print(f"✅ Отправлено {row['name']}")
    
    # Пауза (чтобы не заблокировали)
    import time
    time.sleep(2)
```

---

## CRM

### Отслеживание результатов

```python
import sqlite3
from datetime import datetime

# Создаём таблицу для отслеживания кампании
conn = sqlite3.connect('crm.db')
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS campaign_tracking (
    id INTEGER PRIMARY KEY,
    phone TEXT,
    message_sent TIMESTAMP,
    message_status TEXT,  -- delivered, read, failed
    user_response TEXT,
    response_time TIMESTAMP,
    action_taken TEXT,  -- clicked, bought, etc
    revenue FLOAT,
    notes TEXT
)''')

conn.commit()

# Пример: логируем отправку
def log_message_sent(phone, message_id):
    cursor.execute('''
        INSERT INTO campaign_tracking (phone, message_sent, message_status)
        VALUES (?, ?, 'delivered')
    ''', (phone, datetime.now()))
    conn.commit()

# Пример: логируем ответ
def log_user_response(phone, response_text):
    cursor.execute('''
        UPDATE campaign_tracking
        SET user_response = ?, response_time = ?
        WHERE phone = ? AND response_time IS NULL
        LIMIT 1
    ''', (response_text, datetime.now(), phone))
    conn.commit()

# Пример: логируем покупку
def log_conversion(phone, amount):
    cursor.execute('''
        UPDATE campaign_tracking
        SET action_taken = 'bought', revenue = ?
        WHERE phone = ?
    ''', (amount, phone))
    conn.commit()
```

### Панель аналитики

```python
import pandas as pd

# Считаем метрики
def get_campaign_stats():
    query = '''
        SELECT 
            COUNT(*) as total_sent,
            COUNT(CASE WHEN message_status = 'read' THEN 1 END) as read_count,
            COUNT(CASE WHEN user_response IS NOT NULL THEN 1 END) as responded,
            COUNT(CASE WHEN action_taken = 'bought' THEN 1 END) as conversions,
            SUM(CASE WHEN revenue > 0 THEN revenue ELSE 0 END) as total_revenue
        FROM campaign_tracking
    '''
    
    df = pd.read_sql(query, conn)
    
    # Вычисляем проценты
    df['open_rate'] = (df['read_count'] / df['total_sent'] * 100).round(2)
    df['response_rate'] = (df['responded'] / df['total_sent'] * 100).round(2)
    df['conversion_rate'] = (df['conversions'] / df['total_sent'] * 100).round(2)
    
    return df

stats = get_campaign_stats()
print(f"""
📊 СТАТИСТИКА КАМПАНИИ:
━━━━━━━━━━━━━━━━━━━━━━━━━
Отправлено: {stats['total_sent'][0]}
Прочитано: {stats['read_count'][0]} ({stats['open_rate'][0]}%)
Ответили: {stats['responded'][0]} ({stats['response_rate'][0]}%)
Продали: {stats['conversions'][0]} ({stats['conversion_rate'][0]}%)
Доход: {stats['total_revenue'][0]:,.0f} IDR
━━━━━━━━━━━━━━━━━━━━━━━━━
""")
```

---

## Легально

### ⚠️ ВАЖНЫЕ ВОПРОСЫ

1. **GDPR / Локальные законы (Индонезия)**
   - Собирать контакты без согласия — нарушение
   - Отправлять спам — нарушение
   - **Решение:** Добавить в первое сообщение: "Если не хочешь получать сообщения — ответь STOP"

2. **WhatsApp ToS (Правила WhatsApp)**
   - Массовая рассылка может привести к блокировке
   - **Решение:** Не отправлять 1000+ сообщений в день одним номером
   - Использовать Official WhatsApp Business API через авторизованного партнёра (Twilio, Meta)

3. **IP блокировка при парсинге**
   - Instagram/Facebook могут заблокировать твой IP за скреперинг
   - **Решение:** Использовать VPN, проксии, задержки между запросами

4. **Instagram/Facebook ToS**
   - Скреперинг может нарушить условия
   - **Решение:** Использовать официальные API где возможно

### Минимальный легальный стандарт:
✅ Собирать только публичные данные (биография в Instagram, категория в Google Maps)
✅ Добавлять возможность отписки в каждом сообщении
✅ Не спамить (макс 1-2 сообщения в неделю одному контакту)
✅ Честно представляться ("Это рекламное сообщение")

---

## ПОЛНЫЙ ЦИКЛ: День 1

```python
# ДО УТРА (ночью запускаешь скрипт по крону):

# 1. СБОР
python scripts/collect_from_gmaps.py
python scripts/collect_from_instagram.py
python scripts/collect_from_facebook.py

# 2. ОЧИСТКА
python scripts/normalize_contacts.py
python scripts/validate_whatsapp.py

# 3. КЛАССИФИКАЦИЯ
python scripts/classify_ai.py

# 4. РАССЫЛКА
python scripts/send_whatsapp_campaign.py

# 5. ЛОГИРОВАНИЕ
python scripts/log_results.py

# ДНЁМ (проверяешь результаты):
python scripts/dashboard.py  # Смотришь аналитику
```

---

## Технологический стек

| Компонент | Инструмент | Стоимость |
|-----------|-----------|----------|
| Сбор данных | Google Maps API, instagrapi | $5-20/месяц |
| Валидация номеров | Twilio Lookup | $0.01 за запрос |
| ИИ классификация | OpenAI GPT-3.5 | $0.002 за запрос |
| WhatsApp отправка | Twilio / WhatsApp Business API | $0.07 за сообщение |
| БД | SQLite (бесплатно) или PostgreSQL | Бесплатно |
| Хостинг скрипта | Heroku / PythonAnywhere | $5-10/месяц |
| VPN для парсинга | Bright Data / Oxylabs | $10-50/месяц |
| **ИТОГО** | | **$20-100/месяц** |

**Доход:** 8 ботов × $300 = $2400/месяц = прибыль $2000+ ✅

---

## NEXT STEPS

### Неделя 1:
- [ ] Получить Google Maps API ключ
- [ ] Написать скрипт сбора контактов
- [ ] Протестировать на 100 контактах

### Неделя 2:
- [ ] Подключить WhatsApp Business API (Twilio)
- [ ] Написать скрипт классификации
- [ ] Создать шаблоны сообщений

### Неделя 3:
- [ ] Запустить первую кампанию на 500 контактов
- [ ] Собрать результаты
- [ ] Оптимизировать сообщения

### Неделя 4:
- [ ] Масштабировать на 5000+ контактов
- [ ] Запустить CRM панель
- [ ] Звонить тем, кто ответил → закрывать сделки

---

**Удачи! 🚀**
