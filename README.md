# Uy ishi Telegram boti

Ushbu bot admindan uy ishi vazifalarini qabul qiladi va foydalanuvchilarga yuboradi. Foydalanuvchilar vazifani /done <id> bilan belgilang, admin esa har bir vazifaning kim tomonidan va qachon bajarilganini tekshirishi mumkin.

## Fayllar

- `bot.py` - bot kodi
- `requirements.txt` - Python kutubxonalari
- `homework_bot.db` - avtomatik yaratilib, vazifalar va bajarilganliklar saqlanadi

## O'rnatish

1. Virtual muhit yarating:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Kutubxonalarni o'rnating:

   ```powershell
   pip install -r requirements.txt
   ```

3. Botni ishga tushiring:

   ```powershell
   python bot.py
   ```

## Buyruqlar

- `/start` - bot haqida ma'lumot
- `/tasks` - vazifalarni ko'rish
- `/done <id>` - vazifani bajarilgan deb belgilash
- `/mytasks` - foydalanuvchi bajargan vazifalar
- `/status <id>` - vazifaning bajarilish holati
- `/admin` - admin panel

## 24/7 bepul hosting

Telegram botini 24/7 ishlashi uchun quyidagi bepul xizmatlardan foydalanishingiz mumkin:

1. **Railway** - kichik loyihalar uchun bepul tier. GitHub bilan ulab, `bot.py` faylini deploy qiling.
2. **Fly.io** - Python botlarni joylashda keng ishlatiladi.
3. **PythonAnywhere** - bepul hisobda kichik botlarni ishlatsa bo'ladi, lekin doimiy turmaydi.
4. **Heroku** - endi bepul emas, lekin agar sizda amal qiluvchi dastur bo'lsa, boshqa xizmatlarga qarang.

> Eng oddiy usul: `Railway` yoki `Fly.io` ga kodni yuklang va <code>python bot.py</code> komandasini ishlating.

## Eslatma

Tokenni xavfsiz saqlang. Agar botni umumiy joyga qo'ysangiz, tokenni `bot.py` ichida to'g'ridan-to'g'ri joylashtirmasdan, muhit o'zgaruvchilari orqali foydalaning.
