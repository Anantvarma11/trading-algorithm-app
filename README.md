# AI-Driven Trading Signal Analytics Platform (MVP)

A deterministic, rule-based trading signal platform focused on correctness, explainability, and clean architecture.

> **Status**: MVP Complete (Scope Frozen)
> **Stack**: Python (FastAPI, SQLModel, Pandas), Next.js 14, TailwindCSS, SQLite.

## 🧱 System Architecture

> [!IMPORTANT]
> **Data Source of Truth**:
>
> * **Script A (`load_historical.py`)**: Responsible for initial historical backfill (5Y). Idempotent.
> * **Script B (`run_live.py`)**: Responsible for live, incremental updates.
> * **Frontend**: READ-ONLY. Fetches strictly from the Database.

The application follows a **Signal-First Architecture**, where the backend Logic Engine is the single source of truth for all calculations.

The system is built on two core backend engines that share a common logic module.

```mermaid
graph TD
    A[Data Provider] -->|Historical/Live| B(Signal Logic Engine)
    B -->|Script A: Batch| C{Database}
    B -->|Script B: Live| C
    C -->|Queries| D[FastAPI Backend]
    D -->|JSON| E[Next.js Frontend]
```

### Frontend (React/Vite)

```bash
cd frontend
npm install
npm run dev
# App runs at http://localhost:5173
```

## 🧠 Core Logic & Signal Computation

All signal logic is centralized in `backend/app/engine/logic.py`.
It enforces strict constraints:

1. **NO AI/ML**: Logic is 100% deterministic arithmetic.
2. **Base Signal**: `B` (Buy) if EMAC9 crosses ABOVE SMA18. `S` (Sell) if EMAC9 crosses BELOW SMA18.
3. **Strict Filters**: Signals are tagged with specific condition layers to filter out noise.

### Condition Layers

The system computes which "layers" a signal belongs to at generation time:

* **`base`**: Raw crossover.
* **`filter_sma30`**: Only allow Buy if Price > SMA30 (Trend Confirmation).
* **`filter_1pct`**: Ignore if crossover happens within 1% of Price (Noise).
* **`filter_2pct`**: Ignore if within 2%.
* **`filter_5pct`**: Ignore if within 5%.

## 📜 Two-Script Design

### Script A: `load_historical.py`

* **Purpose**: Bootstraps the database with 5 years of history.
* **Behavior**: Idempotent-ish. Should be run once or to reset data.

### Script B: `run_live.py`

* **Purpose**: Continuous market monitor.
* **Behavior**:
  * Loops every 60s.
  * Fetches latest candle.
  * Updates indicators state.
  * **Idempotency**: Checks if signal exists for (Stock, Date, Type). If yes, skips. If no, inserts.

## 🔌 Swapping Data Providers (Future Work)

The system uses a `MarketDataProvider` interface. To swap Yahoo Finance for MASSIVE API:

1. Open `backend/app/engine/provider.py`.
2. Create class `MassiveProvider(MarketDataProvider)`.
3. Implement `get_historical_data` and `get_latest_price`.
4. Update `backend/scripts/load_historical.py` and `backend/scripts/run_live.py` to instantiate `MassiveProvider()` instead of `YahooFinanceProvider()`.
