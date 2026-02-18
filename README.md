## Secure Vault API
یک API امن برای مدیریت یادداشت‌های شخصی که با تمرکز بر اصول امنیت نرم‌افزار با استفاده از Django REST Framework توسعه یافته است.

## Features
1. **احراز هویت امن (Authentication):** استفاده از `JWT` (JSON Web Tokens)
2. **کنترل دسترسی (Authorization):** جلوگیری از آسیب‌پذیری IDOR
3. **اعتبارسنجی ورودی‌ها (Input Validation):** Sanitization ورودی‌ها
4. **مدیریت اسرار (Secrets Management):** استفاده از `python-decouple`
5. **محدودسازی نرخ درخواست (Rate Limiting):** جلوگیری از Brute-force
6. **ایمن‌سازی CORS:** تنظیم هدرهای CORS

## Setup

```bash

git clone [URL]
cd secure_vault_api

# create virtual env
python -m venv venv
unix : source venv/bin/activate  
win:   venv\Scripts\activate

# Install deps
pip install -r requirements.txt

python manage.py migrate

# for normal dev server:
python manage.py runserver

# access from VM:
python manage.py runserver 0.0.0.0:8000

# Dynamic api schema
http://localhost:8000/api/docs/
```
## API SChema
schema yaml file in project dir
can also create schema using cmd: 
`python manage.py spectacular --file schema.yml`

## Tests
- created tests for valut app. They all run ok. Test names are self-explanatory 
- Rate limit is also tested.

### Note:
- DEBUG=True is intentional for debugging purposes. Prod will have DEBUG=False in .env