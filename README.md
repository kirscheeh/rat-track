# Rat-Track 🐀

A self-hosted web application to keep track of costs, vet appointments, medications, weights, and the general health of your rat mischief.

Built with **FastAPI** (backend), **Streamlit** (frontend), and **PostgreSQL** (database), all orchestrated via **Docker Compose**.

## Features

- **Mischief Management** — Add, update, and track your rats' profiles
- **Weight Tracking** — Log weights and visualize trends over time
- **Vet Appointments** — Schedule, update, and review appointment history
- **Treatment Tracking** — Monitor active and past medications
- **Cost Overview** — Keep tabs on total and per-rat vet expenses
- **Happenings** — Jot down daily observations and notes
- **Dashboard** — At-a-glance overview with reminders and upcoming events

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/)

### Installation

1. Clone this repository:
   ```sh
   git clone https://github.com/your-user/rat-checker.git
   cd rat-checker # obviously enter
   ```

2. Review [`compose.yaml`](compose.yaml) and update the database credentials:
   ```yaml
   environment:
     POSTGRES_USER: your_username
     POSTGRES_PASSWORD: your_secure_password
   ```
   Make sure the `DATABASE_URL` in the `api` service matches.

3. *(Optional)* Adjust the exposed ports in `compose.yaml` if the defaults conflict with your setup.

4. Start everything:
   ```sh
   docker compose up -d
   ```

5. Open the app in your browser: **<http://localhost:9104>**

### Default Ports

| Service  | Port  | Description          |
|----------|-------|----------------------|
| Database | 9102  | PostgreSQL           |
| API      | 9103  | FastAPI backend      |
| Web UI   | 9104  | Streamlit frontend   |

## Rat Images

- **Profile pictures:** Place a JPG in `images/rats/` named exactly like the rat in the database (e.g., `Remy.jpg`).
- **Dashboard slideshow:** Drop any JPG/JPEG into `images/mischief/`.

> **Tip:** For best results, crop images to a square aspect ratio.

## API Documentation

Once running, interactive API docs are available at:

- Swagger UI: **<http://localhost:9103/docs>**
- ReDoc: **<http://localhost:9103/redoc>**

## Tech Stack

| Layer    | Technology |
|----------|------------|
| Backend  | [FastAPI](https://fastapi.tiangolo.com/) + [SQLAlchemy](https://www.sqlalchemy.org/) |
| Frontend | [Streamlit](https://streamlit.io/) + [Plotly](https://plotly.com/python/) |
| Database | [PostgreSQL 16](https://www.postgresql.org/) |
| Runtime  | [Docker Compose](https://docs.docker.com/compose/) |

## License

This project is for personal use. Feel free to fork and adapt it for your own mischief!

## TODO
- better usage of environment to keep credentials out of build
- health-weights: second tab with list of weights, enable filtering by rat
- rat profile happening: add names of other rat(s) if group outing

## Changelog
### v1.0.0 - 2026-03-02
- initial release
- management of mischief, weigt, appointments and treatments
- dashboard as landing page with overview