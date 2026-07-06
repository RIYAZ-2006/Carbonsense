# CarbonSense — Routes & Frontend Integration Guide

A full reference for every backend API route, what it does, what it expects, what it returns, and exactly where in the React frontend it is called.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Frontend Route Map (React Router)](#frontend-route-map-react-router)
3. [API Client Setup](#api-client-setup)
4. [Auth Routes — `/auth`](#auth-routes----auth)
5. [User Routes — `/users`](#user-routes----users)
6. [Activity Routes — `/activities`](#activity-routes----activities)
7. [Predict Routes — `/predict`](#predict-routes----predict)
8. [Simulator Routes — `/simulate`](#simulator-routes----simulate)
9. [Advisor Routes — `/advisor`](#advisor-routes----advisor)
10. [Interview Routes — `/interview`](#interview-routes----interview)
11. [Health Check](#health-check)
12. [Data Flow Diagram](#data-flow-diagram)

---

## Architecture Overview

CarbonSense is a monorepo with a **FastAPI** backend (Python) and a **React + TypeScript** frontend (Vite). The backend serves the compiled frontend from `dist/` in production and exposes a REST API under the paths below.

```
CarbonSense/
├── main.py                    ← FastAPI app entry point, mounts all routers
├── routers/                   ← One router file per domain
│   ├── auth_router.py
│   ├── user_router.py
│   ├── activity_router.py
│   ├── predict_router.py
│   ├── simulator_router.py
│   ├── advisor_router.py
│   └── interview_router.py
├── services/                  ← Business logic (called by routers)
├── ml/                        ← RandomForest + KMeans trained models
├── models/                    ← Beanie (MongoDB ODM) document models
├── schemas/                   ← Pydantic request/response schemas
└── src/                       ← React frontend
    ├── App.tsx                ← React Router page map
    ├── api/client.ts          ← Axios instance + API helpers
    ├── context/AuthContext.tsx
    └── pages/                 ← One page component per route
```

**Base URL:** `http://localhost:8001` (dev) — set via `VITE_API_URL` env var.

**Authentication:** Access tokens are JWTs stored in `localStorage` and attached as `Authorization: Bearer <token>` on every request. Refresh tokens are stored as `httpOnly` cookies and are rotated on use.

---

## Frontend Route Map (React Router)

Defined in `src/App.tsx`. All pages except `/login` live inside `<AppShell>` (the persistent sidebar layout).

| Browser Path | React Component | Requires Auth |
|---|---|---|
| `/login` | `AuthPage` | No |
| `/dashboard` | `Dashboard` | Yes |
| `/log` | `LogActivity` | Yes |
| `/predict` | `Predict` | Yes |
| `/simulate` | `Simulate` | Yes |
| `/advisor` | `Advisor` | Yes |
| `/interview` | `Interview` | Yes |
| `*` (catch-all) | Redirects to `/dashboard` | — |

---

## API Client Setup

**File:** `src/api/client.ts`

A single Axios instance (`api`) is shared by all page components. It handles:

- **Base URL** from `VITE_API_URL` or defaults to `http://localhost:8001`
- **Request interceptor** — attaches `Authorization: Bearer <token>` from `localStorage` on every outgoing request
- **Response interceptor** — on any `401`, silently POSTs to `/auth/refresh` once to rotate the token, retries the original request, and redirects to `/login` if the refresh also fails

Named export groups (`authApi`, `activitiesApi`, `predictApi`, `simulateApi`, `advisorApi`, `interviewApi`) wrap each domain's endpoints. Pages import only the group they need.

---

## Auth Routes — `/auth`

**Router file:** `routers/auth_router.py`  
**Service file:** `services/auth_service.py`  
**Prefix:** `/auth`

### `POST /auth/register`

Registers a new user.

| | |
|---|---|
| **Request body** | `{ username: string, email: string, password: string }` |
| **Response** | `{ message, user: { id, name, email } }` |
| **Status** | `201 Created` |
| **Errors** | `409` if email or username already taken |

**Frontend caller:** `src/pages/AuthPage.tsx`

When the user is in "Create account" mode and submits the form, `AuthPage` calls `useAuth().register(username, email, password)` from `AuthContext`, which calls `authApi.register(payload)` → `POST /auth/register`. On success it navigates to `/dashboard`.

---

### `POST /auth/login`

Logs in an existing user. Sets a `refresh_token` `httpOnly` cookie and returns an access token.

| | |
|---|---|
| **Request body** | `{ email: string, password: string }` |
| **Response** | `{ message, access_token, user: { id, name, email } }` |
| **Cookie set** | `refresh_token` (httpOnly, Strict, 7-day max-age by default) |
| **Errors** | `401` on bad credentials |

**Frontend caller:** `src/pages/AuthPage.tsx`

In "Sign in" mode, form submission calls `useAuth().login(email, password)` → `authApi.login(payload)` → `POST /auth/login`. The returned `access_token` is stored in `localStorage` by `AuthContext`. The browser stores the cookie automatically.

---

### `POST /auth/refresh`

Silently rotates the access + refresh token pair. Called automatically by the Axios interceptor — never called manually by a page component.

| | |
|---|---|
| **Cookie read** | `refresh_token` (from httpOnly cookie) |
| **Response** | `{ message, access_token }` |
| **Cookie set** | New `refresh_token` replaces the old one |
| **Errors** | `401` if token is missing, expired, or revoked |

**Frontend caller:** `src/api/client.ts` — response interceptor fires automatically on any `401` from any request. It posts to `/auth/refresh`, stores the new access token, and retries the failed request transparently. If the refresh itself fails, the user is redirected to `/login`.

---

### `POST /auth/logout`

Revokes the current refresh token.

| | |
|---|---|
| **Cookie read** | `refresh_token` |
| **Response** | `{ message: "Logged out successfully" }` |
| **Cookie cleared** | `refresh_token` deleted |

**Frontend caller:** `src/context/AuthContext.tsx`

Called via `useAuth().logout()`, which is triggered by a "Logout" button in `src/components/Sidebar.tsx`. Calls `authApi.logout()`, clears `localStorage`, and redirects to `/login`.

---

### `POST /auth/logout-all`

Revokes ALL refresh tokens for the current user (signs out every device/session). Requires a valid access token.

| | |
|---|---|
| **Auth** | Bearer access token (JWT) |
| **Response** | `{ message, sessions_ended: number }` |
| **Cookie cleared** | `refresh_token` on this device |

**Frontend caller:** `src/context/AuthContext.tsx` / `src/components/Sidebar.tsx`

Exposed as `authApi.logoutAll()`. Not yet wired to a dedicated button in the current UI but available for future "Sign out everywhere" functionality.

---

## User Routes — `/users`

**Router file:** `routers/user_router.py`  
**Prefix:** `/users`

### `GET /users/me`

Returns the logged-in user's public profile.

| | |
|---|---|
| **Auth** | Bearer access token |
| **Response** | `{ user: { id, name, email, created_at } }` |
| **Errors** | `404` if user record is missing from DB |

**Frontend caller:** `src/context/AuthContext.tsx`

Called on app startup (`useEffect` inside `AuthProvider`) to rehydrate the logged-in user from the stored access token. If the call succeeds, the user object is stored in context. If it fails, the user is treated as unauthenticated.

---

## Activity Routes — `/activities`

**Router file:** `routers/activity_router.py`  
**Service file:** `services/activity_service.py`  
**Prefix:** `/activities`

All routes require a valid Bearer access token.

### `POST /activities`

Logs a single emission-producing activity. Internally calls `calculator.py` to compute CO₂, writes an `Activity` document, then updates/creates the user's monthly `EmissionLog` rollup.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ category: "flight"|"food"|"energy"|"transport", details: object }` |
| **Details shape** | Flight: `{ distance_km, haul_type }` · Food: `{ food_type, quantity_kg }` · Energy: `{ kwh }` or `{ lpg_kg }` · Transport: `{ mode, distance_km }` |
| **Response** | `{ message, activity: { id, category, details, co2_kg, logged_at } }` |
| **Status** | `201 Created` |
| **Errors** | `400` if category is invalid or required detail fields are missing |

**Frontend caller:** `src/pages/LogActivity.tsx`

The page renders a 4-tab category picker (Flight, Food, Energy, Transport). Selecting a tab swaps the sub-form. On submit, `handleSubmit(details)` calls `activitiesApi.log({ category: selected, details })` → `POST /activities`. A success banner is shown for 3.5 seconds. No page navigation occurs.

This endpoint is **also called internally** by the Interview Agent (`services/interview_agent_service.py`) via `log_activity()` when Claude extracts structured activity data from a conversation.

---

### `GET /activities`

Returns the 50 most recent activity records for the authenticated user, newest first.

| | |
|---|---|
| **Auth** | Bearer token |
| **Response** | `{ activities: Activity[] }` |

**Frontend caller:** Not currently called by any page component in the current build (available for a future "History" page).

---

### `GET /activities/summary`

Returns the current month's emission rollup — total CO₂ and breakdown by category.

| | |
|---|---|
| **Auth** | Bearer token |
| **Response** | `{ summary: { period: "YYYY-MM", total_co2_kg: number, by_category: { flight, food, energy, transport } } }` |

**Frontend caller:** `src/pages/Dashboard.tsx`

Called inside a `useEffect` on mount alongside `GET /predict/segment`. The response populates the KPI strip cards ("This month: X kg CO₂") and the Recharts bar chart broken down by category.

---

## Predict Routes — `/predict`

**Router file:** `routers/predict_router.py`  
**Service files:** `ml/predict.py` (RandomForest), `services/prediction_service.py` (KMeans)  
**Prefix:** `/predict`

All routes require a valid Bearer access token.

### `POST /predict/annual-co2`

Runs a hypothetical lifestyle profile through the trained **RandomForest** model to estimate annual CO₂ output. This is a "what-if" prediction — it uses the form inputs, not the user's actual logged data.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ n_flights_year, avg_flight_distance, monthly_kwh, transport_km_week, diet_type: "vegetarian"|"mixed"|"heavy_meat", transport_mode: "car"|"bus"|"train"|"metro"|"motorbike" }` |
| **Response** | `{ predicted_annual_co2_kg: number }` |

**Frontend caller:** `src/pages/Predict.tsx`

The page presents a 6-field form (flights per year, avg flight distance, monthly electricity, weekly transport km, diet type, primary transport mode). Submitting the form calls `predictApi.annualCo2(form)` → `POST /predict/annual-co2`. The response is displayed as a large number with a colour-coded tier badge (Low / Average / High) and a "trees needed to offset" equivalency note.

---

### `GET /predict/segment`

Classifies the user's **actual logged activities** for a given month through the **KMeans** clustering model to assign a lifestyle segment label (e.g. "Eco Warrior", "Average Consumer", "High Emitter").

| | |
|---|---|
| **Auth** | Bearer token |
| **Query param** | `period` (optional, `YYYY-MM` — defaults to current month) |
| **Response** | `{ segment_id, segment_label, period, input_features }` |

**Frontend caller:** `src/pages/Dashboard.tsx`

Called in the same parallel `Promise.all` as `/activities/summary` on Dashboard mount. The `segment_label` string is displayed as a green tag badge in the page header and as a segment card at the bottom of the dashboard.

---

## Simulator Routes — `/simulate`

**Router file:** `routers/simulator_router.py`  
**Service file:** `services/impact_simulator.py`  
**Prefix:** `/simulate`

All four routes are pure CPU math (no database access). They accept current and proposed parameters and return exact CO₂ before/after/savings figures. All require a valid Bearer access token.

### `POST /simulate/flight-swap`

Calculates CO₂ saved by switching flights to fewer flights, trains, or a different haul class.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ n_flights: number, distance_km: number, from_haul: "short"|"medium"|"long", to_alternative: "train"|"fewer_flights"|"short"|"medium"|"long" }` |
| **Response** | `{ current_co2_kg, new_co2_kg, saved_co2_kg, saved_pct }` |

---

### `POST /simulate/diet-change`

Calculates CO₂ saved by changing weekly dietary composition.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ current_food_kg: { [food_type]: kg }, new_food_kg: { [food_type]: kg } }` |
| **Response** | `{ current_co2_kg, new_co2_kg, saved_co2_kg, saved_pct }` |

---

### `POST /simulate/energy-reduction`

Calculates CO₂ saved by cutting monthly electricity usage by a given percentage.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ current_kwh: number, reduction_pct: number }` (reduction_pct is 0–1, e.g. `0.2` = 20%) |
| **Response** | `{ current_co2_kg, new_co2_kg, saved_co2_kg, saved_pct }` |

---

### `POST /simulate/transport-swap`

Calculates CO₂ saved by switching weekly transport mode.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ distance_km_week: number, from_mode: "car"|"bus"|"train"|"metro"|"motorbike", to_mode: "car"|"bus"|"train"|"metro"|"motorbike" }` |
| **Response** | `{ current_co2_kg, new_co2_kg, saved_co2_kg, saved_pct }` |

**Frontend caller (all four):** `src/pages/Simulate.tsx`

The Simulate page has four tabs — "Flight swap", "Diet change", "Energy cut", "Transport swap". Each tab renders its own form. On submit, the tab calls the matching `simulateApi.*()` function. The result is shown in a `ResultPanel` component with before/after/saved/reduction values. Switching tabs clears the previous result.

---

## Advisor Routes — `/advisor`

**Router file:** `routers/advisor_router.py`  
**Service file:** `services/advisor_service.py`  
**Prefix:** `/advisor`

### `POST /advisor/tips`

Sends the user's natural-language question to an **agentic Claude loop**. Claude autonomously calls internal tools (`get_user_emissions`, `simulate_change`) to pull real data and run calculations before composing a personalized, numbers-backed answer. The loop runs for up to 5 iterations.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ question: string }` |
| **Response** | `{ answer: string }` |
| **Latency** | Variable — Claude may call 2–4 tools before replying |

**How the agentic loop works internally:**

1. User question → Claude is given two tools: `get_user_emissions` (reads `EmissionLog` from MongoDB) and `simulate_change` (runs the same math as the `/simulate/*` endpoints)
2. Claude calls `get_user_emissions` to read the user's actual data
3. Claude calls `simulate_change` one or more times to calculate savings for suggested changes
4. Claude returns a final text answer citing real numbers from tool results

**Frontend caller:** `src/pages/Advisor.tsx`

A full-screen chat UI. On first load, starter prompt buttons are shown. Submitting any message (typed or clicked) calls `advisorApi.tips(question)` → `POST /advisor/tips`. The response is appended to the chat as an assistant bubble. Loading is shown as a three-dot animation. The page maintains local message history in `useState` (not persisted to the backend).

---

## Interview Routes — `/interview`

**Router file:** `routers/interview_router.py`  
**Service file:** `services/interview_agent_service.py`  
**Prefix:** `/interview`

### `POST /interview/message`

Sends one conversational turn to the **Interview Agent** — a Claude-powered agent that collects activity data through natural conversation and logs it automatically. Sessions are persisted in MongoDB (`InterviewSession` model) so multi-turn state is maintained server-side.

| | |
|---|---|
| **Auth** | Bearer token |
| **Request body** | `{ session_id?: string, message: string }` — omit `session_id` on first message to start a new session |
| **Response** | `{ session_id: string, reply: string, logged_activities: Activity[], done: boolean }` |

**How the agentic loop works internally:**

1. User message is appended to the session's message history
2. Claude is prompted with the full conversation history and a `log_activities` tool
3. If Claude has enough information to log an activity, it calls `log_activities` with structured JSON
4. The service calls `log_activity()` (the same function as `POST /activities`) for each extracted activity
5. Tool results are fed back to Claude, which confirms what was logged and asks for more if needed
6. When Claude stops using tools, its final text reply is returned along with all newly logged activities
7. Session history is saved to MongoDB for the next turn

**Frontend caller:** `src/pages/Interview.tsx`

A chat-style page that auto-starts a new session on mount (sends `{ message: "hi" }` with no `session_id`). The agent's greeting is displayed immediately. Subsequent user messages are sent with the `session_id` returned from the previous turn to continue the conversation. When `done: true` is returned, the input bar is hidden and a "Session complete" confirmation banner appears. A "New session" button resets state and starts fresh.

---

## Health Check

### `GET /health`

Simple liveness probe. No authentication required.

| | |
|---|---|
| **Response** | `{ status: "healthy", service: "carbonsense" }` |

Used by Docker Compose and infrastructure health checks.

---

## Data Flow Diagram

```
Browser (React)
│
│  localStorage: access_token
│  httpOnly cookie: refresh_token
│
├─── GET /health              ← infrastructure / Docker
│
├─── POST /auth/register      ← AuthPage (register mode)
├─── POST /auth/login         ← AuthPage (login mode)
├─── POST /auth/refresh       ← Axios interceptor (auto, on 401)
├─── POST /auth/logout        ← Sidebar logout button
├─── POST /auth/logout-all    ← (available, not yet in UI)
│
├─── GET  /users/me           ← AuthContext (on app load)
│
├─── Dashboard page
│     ├── GET  /activities/summary  ← monthly CO₂ KPI cards + bar chart
│     └── GET  /predict/segment     ← KMeans lifestyle segment badge
│
├─── LogActivity page
│     └── POST /activities          ← manual activity form (4 sub-forms)
│
├─── Predict page
│     └── POST /predict/annual-co2  ← RandomForest what-if estimator
│
├─── Simulate page
│     ├── POST /simulate/flight-swap
│     ├── POST /simulate/diet-change
│     ├── POST /simulate/energy-reduction
│     └── POST /simulate/transport-swap
│
├─── Advisor page
│     └── POST /advisor/tips        ← Claude agentic loop (reads DB, runs sims)
│                                       internally calls get_user_emissions + simulate_change
│
└─── Interview page
      └── POST /interview/message   ← Claude interview agent (multi-turn)
                                        internally calls log_activity() on your behalf
```

---

## Token Lifecycle

```
Login → access_token (15 min JWT) stored in localStorage
                   + refresh_token (7 day JWT) stored as httpOnly cookie

Any API call → Axios attaches Bearer token from localStorage

401 received → Axios interceptor fires POST /auth/refresh
             ← New access_token returned, stored in localStorage
             ← New refresh_token cookie set
             → Original request retried automatically

Logout → POST /auth/logout → refresh_token revoked in DB, cookie cleared
       → localStorage cleared → user redirected to /login
```

---

*Generated from source: `routers/`, `services/`, `src/pages/`, `src/api/client.ts`*
