## 🏨 LLM Hotel Booking Agent with Tool Integration

An LLM-driven hotel booking agent built with LangChain that performs hotel search, offer retrieval, booking, and optional email notification using external APIs and structured tool calls.

The agent avoids hallucinations by relying strictly on tool outputs, schema-validated responses, and deterministic tool-first reasoning.

# 🧭 Overview

This project implements a tool-integrated LLM agent that enables users to:

Search for hotels by city

Retrieve offers for specific check-in dates

Select a hotel

Confirm and book a room

Optionally receive an email confirmation

The agent integrates with the Amadeus API and uses structured tool outputs validated with Pydantic schemas to ensure deterministic and safe behavior.

# 🏗 Architecture
* System Layers
* User Input
    ↓
* LangChain Agent (create_agent)
    ↓
* Tool Layer
    ↓
* External APIs (Amadeus)
    ↓
* Optional Email Service

# Components
1️⃣ LangChain Agent

Created via create_agent

Enforces tool-first reasoning

Prevents hallucinated data

Calls tools explicitly

2️⃣ Tool Layer

get_access_token

search_hotels

hotel_offers

book_hotel

human_input

send_booking_email

All tools return structured schema outputs.

3️⃣ External APIs

Amadeus API

OAuth token management (cached access token)

4️⃣ Optional Email Service

Sends booking confirmation via SMTP

🔄 Core Flow
1. Hotel Search

User provides:

City code

Agent calls:

search_hotels(city)


Returns structured hotel list.

2. Offer Retrieval

User provides:

Check-in date

Agent calls:

hotel_offers(hotel_id, checkin)


Returns structured offer list.

3. Human Confirmation

Agent calls:

human_input()


User confirms hotel selection.

4. Booking

Agent calls:

book_hotel(offer_id)


Returns booking confirmation.

5. Optional Email

Agent calls:

send_booking_email()


Sends booking confirmation email.

✨ Features

City-based hotel search

Offer retrieval with check-in date

Structured Pydantic schema outputs

Robust API error handling

Human-in-the-loop confirmations

Deterministic tool-first reasoning

No hallucinated hotel or price data

Optional booking confirmation email

Fallback handling when no offers found

# 🔐 Environment Variables
Variable	Description
AMADEUS_API_KEY	Amadeus API key
AMADEUS_API_SECRET	Amadeus API secret
AMADEUS_BASE_URL	Amadeus base URL
SMTP_USER	Email username
SMTP_PASS	Email password


# 📄 License

[MIT] Specify your license here (e.g., MIT License).