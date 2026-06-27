<<<<<<< HEAD
# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```

You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
=======
# Carbon Footprint Advisor

An AI-powered platform that interviews users about their lifestyle, calculates
their carbon footprint, predicts their annual emissions with a Random Forest
model, segments them with KMeans, simulates "what-if" scenarios, and generates
personalized AI-driven sustainability plans.

## Architecture / Data Flow

```
User
  -> AI Interview Agent      (conversational chatbot, OpenAI)
  -> Data Extraction          (free text -> structured JSON)
  -> MongoDB                  (store lifestyle profile)
  -> Carbon Calculator        (rule-based emission breakdown)
  -> Random Forest Model      (predicts annual_emission)
  -> KMeans Segmentation       (Eco Friendly / Moderate / High Emitter)
  -> Impact Simulator          (what-if scenario deltas)
  -> AI Sustainability Advisor (personalized recommendations)
  -> Personalized Action Plans (weekly/monthly/annual goals)
  -> Dashboard                 (charts + progress tracking)
```

## Tech Stack

- **Frontend:** React, TypeScript, Tailwind CSS, Recharts
- **Backend:** FastAPI, Pydantic, JWT auth
- **Database:** MongoDB
- **ML:** scikit-learn (RandomForestRegressor, KMeans)
- **AI:** OpenAI API with structured output extraction
- **Deployment:** Docker, Docker Compose

## Project Structure

```
carbon-footprint-advisor/
├── core/        # Shared, dependency-free business logic (emission factors,
│                # carbon calculator). Imported by backend, ml, and data scripts.
├── backend/     # FastAPI app: routes, services, MongoDB models, JWT auth
├── frontend/    # React + TypeScript + Tailwind + Recharts dashboard
├── ml/          # Training scripts for Random Forest + KMeans, saved models
├── data/        # Synthetic dataset generator + generated CSV
└── docker/      # Dockerfiles + docker-compose.yml
```

## Build Roadmap

| Phase | Module | Status |
|-------|--------|--------|
| 1 | Carbon Calculator core (`core/`) | ✅ Done |
| 2 | Synthetic dataset generator (10k users, 3 personas) | ⏳ Next |
| 3 | Random Forest model (train + predict API) | Pending |
| 4 | KMeans segmentation (train + segment API) | Pending |
| 5 | FastAPI backend skeleton (MongoDB, JWT) | Pending |
| 6 | Impact Simulator API | Pending |
| 7 | AI Interview Agent + Data Extraction (OpenAI) | Pending |
| 8 | AI Sustainability Advisor + Action Plans | Pending |
| 9 | Dashboard aggregation API | Pending |
| 10 | React/TS/Tailwind/Recharts frontend | Pending |
| 11 | Docker + docker-compose + deployment guide | Pending |

## Phase 1: Carbon Calculator (this phase)

**Files:**
- `core/config.py` — all emission factors in one place (kg CO2e per unit).
  Defaults are calibrated for an India grid (~0.82 kg CO2e/kWh). Edit this
  file to localize for another country.
- `core/carbon_calculator.py` — pure functions that turn a lifestyle input
  dict into an annual emission breakdown (`transport`, `electricity`, `food`,
  `flight`, `waste`, `shopping`, `total`), all in kg CO2e/year.
- `core/demo.py` — sanity check against three sample profiles (eco-friendly,
  average, high emitter). Run with `python3 -m core.demo`.

**Design decisions worth knowing about:**
- This module has **no external dependencies** (no FastAPI, no MongoDB, no
  ML libraries). Every later phase imports it as-is, so the emission math is
  guaranteed to be identical everywhere — the dataset labels, the API
  response, and the simulator all agree by construction.
- `shopping` is included as a 6th category beyond the spec's 5 (transport,
  electricity, food, flight, waste). Since `shopping_score` is collected as
  an ML feature anyway, it felt wrong to silently drop its emissions from the
  total. The 5 spec categories are still all present individually.
- `family_size` is collected but not used inside the calculator itself — the
  totals represent the *individual user's* footprint as reported. We'll use
  `family_size` later for per-capita comparisons on the dashboard.
- All emission factors live in one dict in `config.py` specifically so they
  can be tuned without touching any calculation logic.

### Running it

```bash
cd carbon-footprint-advisor
python3 -m core.demo
>>>>>>> 0c267e45b29ebf2a13606beb6ded838c2e4ee415
```
