# SevaPath

SevaPath is a Vedic astrology-guided charitable donation platform. It recommends personalised **seva** (acts of service) based on a donor's birth chart and planetary dashas, then connects them to verified NGOs aligned with those remedies.

---

## Architecture

```
SevaPath/          React Native mobile app (Expo)
src/               FastAPI backend (Python)
ngo-portal/        NGO web dashboard (JavaScript)
admin-portal-html/ Admin web dashboard (HTML)
```

---

## Mobile App — `SevaPath/`

Built with **React Native + Expo 54** and **TypeScript**.

### Tech stack
- Expo Router (file-based navigation)
- React Native Paper (UI components)
- i18next (English + Hindi localisation)
- React Native Reanimated + Gesture Handler

### Screens
| Tab | Description |
|-----|-------------|
| Home | Personalised dasha card, featured NGOs, recommended seva |
| My Seva | Active and upcoming seva commitments |
| History | Past donation history |
| Profile | Account settings, family members, birth details |

Additional screens: NGO detail, planet detail, guest horoscope, birth details form, family member management.

### Running locally

```bash
cd SevaPath
npm install
npm start          # Expo dev server
npm run android    # Android
npm run ios        # iOS
```

---

## Backend API — `src/`

Built with **FastAPI + Python** and **PostgreSQL**.

### Tech stack
- FastAPI + Uvicorn
- SQLAlchemy ORM + Alembic migrations
- PostgreSQL (Redis for caching)
- JWT authentication
- Razorpay payment gateway
- jyotishganit (Vedic astrology / dasha calculations)

### Key modules

| Module | Responsibility |
|--------|---------------|
| `auth` | Donor registration & JWT login |
| `vedic_astrology` | Birth chart & dasha API |
| `donation` | One-time and recurring donations |
| `ngo` | NGO discovery and profiles |
| `payment` | Razorpay integration |
| `receipt` | Tax-compliant PDF receipts |
| `analytics` | Donation reporting |
| `fraud` | QR code & VPA verification |
| `family_members` | Multi-member birth detail management |
| `admin_*` | Admin-only management endpoints |

### Running locally

```bash
# Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS/Linux

pip install -r requirements.txt

# Copy and fill in environment variables
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start the server
uvicorn src.main:app --reload
```

API docs available at `http://localhost:8000/docs` once running.

### Running with Docker

```bash
docker-compose up --build
```

---

## Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `SECRET_KEY` | JWT signing secret |
| `RAZORPAY_KEY_ID` | Razorpay API key |
| `RAZORPAY_KEY_SECRET` | Razorpay secret |

---

## Running Tests

```bash
pytest
pytest --cov=src tests/   # with coverage
```

---

## Project Structure

```
SevaPath/
├── app/
│   ├── (tabs)/          # Bottom tab screens
│   ├── _components/     # Shared UI components
│   └── ...              # Individual screens
├── components/ui/        # Reusable UI primitives
├── constants/            # Theme and API config
├── i18n/locales/         # en / hi translations
├── services/             # API client
└── utils/                # Helpers

src/
├── api/                  # FastAPI route handlers
├── services/             # Business logic
├── models/               # SQLAlchemy models
├── schemas/              # Pydantic schemas
└── middleware/           # Auth middleware
```

---

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes
4. Push and open a pull request against `main`
