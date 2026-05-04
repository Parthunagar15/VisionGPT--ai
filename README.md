# VisionGPT — AI Image Generator ✦

A full-stack AI image generation SaaS built with **Django** (backend) and **HTML/CSS/JavaScript** (frontend). VisionGPT allows users to generate stunning images from text prompts by running multiple AI models in parallel.

## ✨ Features

- 🎨 **Parallel AI Image Generation** — Generate images simultaneously using three different models:
  - **ClipDrop API** (Fast & HD)
  - **DALL-E 3** (via Pollinations AI - Free & Highly Detailed)
  - **Stable Diffusion XL** (Artistic & Highly Customizable)
- 🔐 **Advanced Authentication** — Standard password login, **OTP-based passwordless login**, and full password reset functionality.
- 📧 **Email Integration** — Automated SMTP emails for sign-ups, OTP requests, and credit purchases.
- 💳 **Credit & Transaction System** — Users start with 5 free credits. Features a full transaction tracking system for paid plans (Basic, Advanced, Business).
- 📊 **User Dashboard** — View your generated image gallery, download past images, and track your remaining credits.
- 🔐 **Secure Configuration** — Uses `python-decouple` and `.env` to securely manage API keys and email credentials.

## 📂 Project Structure

```text
visiongpt/
├── .env                             # Environment variables (API keys, Email credentials)
├── requirements.txt                 # Python dependencies
├── manage.py
├── media/generated/                 # Locally saved AI-generated images
├── visiongpt_project/               # Django project config (settings, urls, wsgi)
├── visiongpt_app/                   # Main Django application
│   ├── models.py                    # UserProfile, GeneratedImage, Transaction models
│   ├── views.py                     # Core logic, Parallel generation APIs, OTP handling
│   ├── admin.py                     # Custom Django admin panel interfaces
│   ├── urls.py                      # App-level routing
│   └── templates/                   # HTML Templates
│       ├── base.html                # Base layout (Navbar, Footer, Toast notifications)
│       ├── registration/            # Password reset templates
│       └── visiongpt_app/           # Index, Dashboard, Login, OTP, Pricing pages
└── static/
    ├── css/style.css                # Custom dark luxury theme styling with neon accents
    └── js/main.js                   # Parallel API fetching, DOM manipulation, UI interactivity
## Setup

### 1. Clone & Install

```bash
cd visiongpt
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```



### 2. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create Superuser (optional)

```bash
python manage.py createsuperuser
```

### 4. Start Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000

## Pages

| URL | Description |
|-----|-------------|
| `/` | Homepage with hero + image generator |
| `/pricing/` | Plans & pricing |
| `/register/` | Create account (5 free credits) |
| `/login/` | Sign in |
| `/dashboard/` | View images + credits |
| `/generate/` | POST API endpoint for image generation |
| `/buy/<plan>/` | Simulate credit purchase |
| `/admin/` | Django admin panel |



## Deploying to Production

1. Set `DEBUG = False` in settings
2. Use a proper `SECRET_KEY` from environment
3. Add `whitenoise` for static files (already in requirements)
4. Use PostgreSQL instead of SQLite
5. Configure `ALLOWED_HOSTS`

```python
MIDDLEWARE = [
    'whitenoise.middleware.WhiteNoiseMiddleware',
    ...
]
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'




```
