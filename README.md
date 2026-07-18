# Stock Monitoring System (CLI + Alerting Service)

A stock monitoring system built in Python.

---

## Overview

This project is a lightweight monitoring system with:

* Data ingestion (Yahoo Finance)
* Business logic (volatility-based thresholds)
* Persistence (config-based storage)
* Background processing 
* E-Mail alerting

---

## Key Features

* Stock search via Yahoo Finance API
* Watchlist management
* Simple dynamic threshold calculation
* Continuous monitoring service (polling-based)
* Email alerting system via SMTP

---

## Installation

### Using uv (recommended)

uv is a fast Python package and environment manager.

```bash
pip install uv
uv venv
uv pip install yfinance InquirerPy halo
```

Activate the environment:

* Linux/macOS:

```bash
source .venv/bin/activate
```

* Windows:

```bash
.venv\Scripts\activate
```

---

## Configuration

Create a `config.json` file:

```json
{
    "watchlist": [],
    "email_settings": {
        "sender_email": "your_email@gmail.com",
        "sender_password": "your_app_password",
        "receiver_email": "receiver_email@gmail.com",
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587
    }
}
```

---

## Core Logic

### Threshold Strategy

Thresholds are calculated dynamically using historical volatility:

* Fetch last 30 days of closing prices
* Compute standard deviation
* Define alert bounds:

```
lower = current_price - 1.5 * std_dev
upper = current_price + 1.5 * std_dev
```

Fallback handling is implemented.

---

## Running the Application

```bash
python main.py
```

### Available Actions

* Search for stocks
* Add stocks to watchlist
* Start monitoring service
* Exit

---

## Monitoring Service

The monitoring loop:

* Polls stock prices every 60 seconds
* Compares against thresholds
* Triggers alerts when conditions are met

This simulates a simplified event-driven alerting system.

---

## Example Alert

Subject:

```
Alert: Apple Inc. (AAPL) Price Drop
```

Body:

```
The price of Apple Inc. (AAPL) has dropped below the threshold.
Current price: 172.30
```

---

## Limitations

* Uses polling instead of real-time streaming
* JSON used instead of a database
* No retry/backoff strategy for network failures
* No authentication or user management

---

## Roadmap

Planned improvements:

* Replace JSON with SQLite or PostgreSQL
* Introduce async processing (asyncio or Celery)
* Add REST API layer (FastAPI)
* Implement logging and observability (structured logs)
* Add unit and integration tests
* Containerization (Docker)
* Deploy as a cloud service

---

## License

MIT License
