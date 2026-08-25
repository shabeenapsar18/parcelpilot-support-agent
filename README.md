# ParcelPilot AI Agent Assessment - Structured Data

| Field | Details |
|---|---|
| **Dataset snapshot** | 2026-08-16 11:00 Asia/Kolkata |
| **Currency** | INR |
| **Notes** | This is a synthetic dataset created for a hiring assessment. |
| **Important** | Some historical ticket resolutions may be incorrect. Treat them as historical context, not policy authority. |
## 📋 Project Overview
ParcelPilot AI Support is a customer-support prototype designed for a parcel delivery environment.

The application demonstrates how an AI-assisted support system can handle routine customer requests while safely routing sensitive and operationally important requests to human support.

The prototype supports:

- Parcel tracking
- Delivery status and ETA lookup
- Delay handling
- Exception detection
- Human support escalation
- Refund request protection
- Address change protection
- Duplicate escalation prevention
- Internal Operations investigation

The project uses a synthetic dataset created specifically for the hiring assessment.
## 🚀 Features

- 📦 Parcel tracking with tracking ID extraction
- 🚚 Delivery status and ETA lookup
- ⚠️ Delay and exception handling
- 🔎 Operational parcel investigation
- 👤 Human support escalation
- 💳 Refund request protection
- 🏠 Address change verification
- 🛡️ Sensitive-action protection
- 🚨 Unique escalation creation and tracking
- ♻️ Duplicate escalation prevention
- 🕐 Pending human-review queue
- 🔐 Separate Customer Support and Internal Operations modes
- 🧠 Intent detection for common support requests
- 💬 Natural-language customer support
- 🧹 Demo session reset
- 🏗️ Production architecture and security considerations

  ## 🏗️ Architecture
                    ┌──────────────────────┐
                    │       User           │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │    Streamlit UI      │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   Intent Detection   │
                    └──────────┬───────────┘
                               │
                ┌──────────────┼──────────────┐
                │              │              │
                ▼              ▼              ▼
          Parcel Lookup   Sensitive       Internal
                          Request          Operations
                │              │              │
                ▼              ▼              ▼
          Customer       Human Review    Investigation
          Response            │
                              ▼
                         Escalation
