# 🎬 ReelAI — AI-Powered Movie Recommendation System

ReelAI is a full-stack Django web application that recommends movies using a **content-based AI recommendation engine** (TF-IDF + Cosine Similarity), wrapped in a modern, Netflix-inspired dark UI.

![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🌐 Live Demo

https://reelai-w1c2.onrender.com

---

## ✨ Features

| Feature | Description |
|---|---|
| 🎨 **Netflix-inspired UI** | Dark theme, hero banner, horizontal carousels, responsive grid |
| 🔐 **Authentication** | Register, login, logout, and editable profile (avatar, bio, favorite genre) |
| 🔍 **Movie Search** | Search by title, genre, cast, director, or keywords |
| 🤖 **AI Recommendation Engine** | Content-based filtering — TF-IDF vectorization + Cosine Similarity over genres, overview, cast, director, and keywords |
| 🎯 **Personalized Recommendations** | Aggregates similarity across a user's favorites + watch history to suggest unseen movies |
| ❤️ **Favorites** | Save/remove movies to a personal favorites list |
| 🕒 **Watch History** | Automatically logged when viewing a movie's details, with a clear-history option |
| 🔖 **Watch Later** | A separate personal queue, independent of favorites |
| 🎞️ **Movie Details Page** | Poster, synopsis, cast, director, genres, rating, runtime, and "More Like This" |
| 📱 **Responsive Design** | Works cleanly across desktop, tablet, and mobile breakpoints |
| 🛠️ **Admin Panel** | Manage movies, users, favorites, watch history via Django Admin |
| 🗄️ **SQLite Database** | Zero-config local database, seeded from a CSV dataset |

---

## 🧠 How the Recommendation Engine Works

`movies/recommendation.py` implements **content-based filtering**:

1. Every movie is turned into a single text blob combining its **genres + overview + director + cast + keywords** (see `Movie.combined_features`).
2. `TfidfVectorizer` (scikit-learn) converts the whole movie catalog into a TF-IDF matrix, weighting distinctive terms higher than common ones.
3. `cosine_similarity` compares a movie's vector against every other movie's vector to rank the closest matches — powering the **"More Like This"** section on the details page.
4. For **personalized recommendations**, the vectors of every movie a user has favorited or watched are averaged, and the highest-scoring *unseen* movies are surfaced on `/recommendations/`.
5. The TF-IDF matrix is built once and cached in memory; it automatically rebuilds if the movie catalog changes size.

---

## 🗂️ Project Structure

```
ReelAI/
├── accounts/            # Auth: register, login, profile
├── movies/               # Core app: models, views, recommendation engine
│   └── management/commands/load_movies.py   # CSV → DB loader
├── config/                # Django project settings & URLs
├── dataset/movies.csv    # Seed dataset (120 movies)
├── static/                # CSS, JS, icons, images
├── templates/             # Base layout, navbar, footer
├── requirements.txt
├── manage.py
└── README.md
```
### 📸 Screenshots

### Signup/Signin page
![signup/signin](screenshots/signup-signin.png)

### Home page
![Home](screenshots/Home.png)

### Browse/search movies page
![Browse/search](screenshots/browse.png)

### Movies Recommendation for you page
![Movie Recommendation](screenshots/recommendation.png)

### Favourites page 
![favourites](screenshots/favourites.png)

### Watchlater page 
![watchlater](screenshots/watchlater.png)

---
## 🚀 Getting Started

### 1. Clone & create a virtual environment
```bash
git clone <your-repo-url>
cd ReelAI
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Apply migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Load the movie dataset
```bash
python manage.py load_movies
```
This reads `dataset/movies.csv` and populates the `Movie` table. Re-run anytime with `--flush` to reset, or `--path` to point at your own CSV.

### 5. Create an admin superuser
```bash
python manage.py createsuperuser
```

### 6. Run the development server
```bash
python manage.py runserver
```
Visit **http://127.0.0.1:8000/** — the admin panel is at **/admin/**.

---

## 📄 Dataset Format

`dataset/movies.csv` columns:

```
movie_id, title, genres, release_year, director, cast, overview, keywords, runtime, rating, language, poster_url
```

`genres` and `cast`/`keywords` are pipe- or comma-separated respectively. Swap in your own CSV (e.g. a full TMDB export) as long as it follows this schema, then re-run `load_movies`.

---

## 🔑 Key URLs

| URL | Purpose |
|---|---|
| `/` | Home — hero + genre carousels |
| `/search/?q=...` | Search results |
| `/movie/<id>/` | Movie details + similar movies |
| `/recommendations/` | Personalized "For You" recommendations |
| `/favorites/` | Your saved favorites |
| `/watch-later/` | Your watch-later queue |
| `/history/` | Watch history (with clear option) |
| `/accounts/register/` `/accounts/login/` `/accounts/profile/` | Auth & profile |
| `/admin/` | Django admin panel |

---

## 🛠️ Tech Stack

- **Backend:** Django 6.0 (Python 3.12)
- **AI/ML:** scikit-learn (TF-IDF, Cosine Similarity), pandas, numpy
- **Database:** SQLite
- **Frontend:** HTML5, CSS3 (custom, Netflix-inspired), vanilla JavaScript
- **Media:** Pillow (avatar uploads)

---

## 🚀 Deploying to Render (free)

The project is pre-configured for [Render](https://render.com) — free tier, native Django support, no server setup.

1. **Push this project to a GitHub repo** (the `.gitignore` already excludes `venv/`, `db.sqlite3`, and `staticfiles/`).
2. **Create a free PostgreSQL database** on Render (Dashboard → New → PostgreSQL). SQLite's file storage doesn't survive redeploys on most hosts, so the app automatically switches to Postgres in production via the `DATABASE_URL` environment variable — no code changes needed.
3. **Create a new Web Service** on Render, connect your GitHub repo, and set:
   - **Build Command:** `bash build.sh`
   - **Start Command:** `gunicorn config.wsgi:application`
4. **Set environment variables** on the Web Service:
   | Key | Value |
   |---|---|
   | `SECRET_KEY` | a long random string (generate one: `python -c "import secrets; print(secrets.token_urlsafe(50))"`) |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | your Render URL, e.g. `reelai.onrender.com` |
   | `DATABASE_URL` | auto-filled by Render if you link the Postgres database from step 2 |
5. **Deploy.** `build.sh` runs migrations, collects static files, and seeds the movie catalog automatically on first deploy.
6. **Create an admin user** for the live site (Render Dashboard → your service → Shell):
   ```bash
   python manage.py createsuperuser
   ```

Render's free tier spins the app down after ~15 minutes of inactivity — the first request after a quiet period takes a few extra seconds to wake up. That's normal and fine for a portfolio project.

---

## 📌 Notes for Deployment

- Set `DEBUG = False` and a real `SECRET_KEY` via environment variables before deploying — never hardcode them.
- Set `ALLOWED_HOSTS` to your actual domain via the `ALLOWED_HOSTS` environment variable.
- Production security headers (HTTPS redirect, secure cookies, HSTS) activate automatically once `DEBUG=False`.
- Static files are served via WhiteNoise — no separate static file host needed.
- SQLite is used locally; set `DATABASE_URL` in production to switch to PostgreSQL automatically.

---

## 📃 License

This project is built for educational/portfolio purposes. Movie posters are served directly from TMDB's image CDN (`image.tmdb.org`) and movie metadata (titles, cast, overviews) is sourced from TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB.
