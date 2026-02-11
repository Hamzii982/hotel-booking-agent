from dotenv import load_dotenv
import requests
from langchain.tools import tool
from schemas import HotelSearchResult, HotelSummary, OfferResult, HotelOfferSummary, BookingResult
import os

load_dotenv()

AMADEUS_CLIENT_ID = os.getenv("AMADEUS_API_KEY")
AMADEUS_CLIENT_SECRET = os.getenv("AMADEUS_API_SECRET")
AMADEUS_BASE = os.getenv('AMADEUS_BASE_URL')
TOKEN_CACHE = {"token": None}

# ---------- TOKEN ----------
@tool
def get_access_token() -> str:
    """Get Amadeus OAuth bearer token using client credentials."""
    
    if TOKEN_CACHE["token"]:
        return TOKEN_CACHE["token"]
    
    r = requests.post(
        f"{AMADEUS_BASE}/v1/security/oauth2/token",
        data={
            "grant_type": "client_credentials",
            "client_id": AMADEUS_CLIENT_ID,
            "client_secret": AMADEUS_CLIENT_SECRET,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    
    r.raise_for_status()
    token = r.json()["access_token"]
    TOKEN_CACHE["token"] = token
    return token


# ---------- HOTEL SEARCH ----------
@tool
def search_hotels(city_code: str) -> dict:
    """Search hotels in a city by city code"""
    
    token = get_access_token.invoke({})
    
    try:
        r = requests.get(
            f"{AMADEUS_BASE}/v1/reference-data/locations/hotels/by-city",
            params={
                "cityCode": city_code,
                "radius": 5,
                "radiusUnit": "KM",
                "hotelSource": "ALL",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
    
        data = r.json()
        
    except Exception as e:
        return HotelSearchResult(
            success=False,
            error_message=f"request_failed: {str(e)}"
        ).model_dump()
    
    # ---------- API ERROR OBJECT ----------
    if "errors" in data:
        err = data["errors"][0]

        return HotelSearchResult(
            success=False,
            error_code=int(err.get("code", 0)),
            error_message=err.get("title", "api_error")
        ).model_dump()

    # ---------- EMPTY RESULT ----------
    hotels_raw = data.get("data", [])

    if not hotels_raw:
        return HotelSearchResult(
            success=False,
            error_message="no_hotels_found"
        ).model_dump()

    # ---------- NORMALIZE + LIMIT ----------
    hotels = []

    for h in hotels_raw[:5]:
        try:
            hotels.append(
                HotelSummary(
                    hotel_id=h["hotelId"],
                    name=h["name"],
                    city=h.get("address", {}).get("cityName", ""),
                    distance_km=h.get("distance", {}).get("value")
                )
            )
        except KeyError:
            continue  # skip malformed rows

    if not hotels:
        return HotelSearchResult(
            success=False,
            error_message="no_valid_hotels"
        ).model_dump()

    return HotelSearchResult(
        success=True,
        hotels=hotels
    ).model_dump()


# ---------- OFFERS ----------
@tool
def hotel_offers(hotel_ids: list[str], checkin: str) -> dict:
    """Get best hotel offers from list of hotel ids on check-in date (YYYY-MM-DD)."""
    
    token = get_access_token.invoke({})
    
    try:
        r = requests.get(
            f"{AMADEUS_BASE}/v3/shopping/hotel-offers",
            params={
                "hotelIds": hotel_ids,
                "adults": 1,
                "checkInDate": checkin,
                "roomQuantity": 1,
                "paymentPolicy": "NONE",
                "bestRateOnly": "true",
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        
        data = r.json()
        
    except Exception as e:
        return OfferResult(
            success=False,
            error_message=str(e)
        ).model_dump()
        
    # ---------- API ERROR PATH ----------
    if "errors" in data:
        err = data["errors"][0]

        return OfferResult(
            success=False,
            error_code=int(err.get("code", 0)),
            error_message=err.get("title")
        ).model_dump()

    # ---------- EMPTY DATA ----------
    if not data.get("data"):
        return OfferResult(
            success=False,
            error_message="No offers returned"
        ).model_dump()

    # ---------- NORMAL PATH ----------
    offers_raw = data["data"][0].get("offers", [])[:3]
    hotel_id = data["data"][0].get("hotel", [])["hotelId"]
    hotel_name = data["data"][0].get("hotel", [])["name"]
    hotel_address = data["data"][0].get("hotel", [])["cityCode"]

    offers = [
        HotelOfferSummary(
            offer_id=o["id"],
            hotel_id=hotel_id,
            hotel_name=hotel_name,
            address=hotel_address,
            price_total=float(o["price"]["total"]),
            currency=o["price"]["currency"],
            checkin=checkin
        )
        for o in offers_raw
    ]

    return OfferResult(
        success=True,
        offers=offers
    ).model_dump()


# ---------- BOOK ----------
@tool
def book_hotel(offer_id: str) -> dict:
    """Book a hotel using an Amadeus hotel offer ID."""
    
    token = get_access_token.invoke({})
    
    body = {
        "data": {
            "type": "hotel-order",
            "guests": [{
                "tid": 1,
                "title": "MR",
                "firstName": "BOB",
                "lastName": "SMITH",
                "phone": "+33679278416",
                "email": "bob.smith@email.com"
            }],
            "travelAgent": {"contact": {"email": "bob.smith@email.com"}},
            "roomAssociations": [{
                "guestReferences": [{"guestReference": "1"}],
                "hotelOfferId": offer_id
            }],
            "payment": {
                "method": "CREDIT_CARD",
                "paymentCard": {
                    "paymentCardInfo": {
                    "vendorCode": "VI",
                    "cardNumber": "4151289722471370",
                    "expiryDate": "2026-08",
                    "holderName": "BOB SMITH"
                    }
                }
            }
        }
    }

    try:
        r = requests.post(
            f"{AMADEUS_BASE}/v2/booking/hotel-orders",
            json=body,
            headers={"Authorization": f"Bearer {token}"}
        )
    
        data = r.json()
        
    except Exception as e:
        return BookingResult(
            success=False,
            error_message=f"request_failed: {str(e)}"
        ).model_dump()

    # ---------- API ERROR ----------
    if "errors" in data:
        err = data["errors"][0]
        return BookingResult(
            success=False,
            error_code=int(err.get("code", 0)),
            error_message=err.get("title", "booking_error")
        ).model_dump()

    # ---------- DATA MISSING ----------
    if "data" not in data or not data["data"]:
        return BookingResult(
            success=False,
            error_message="no_booking_data_returned"
        ).model_dump()

    try:
        booking_data = data["data"]
        print(booking_data)
        booking_id = booking_data.get("id")
        status = booking_data["hotelBookings"][0].get("bookingStatus") \
            if booking_data.get("hotelBookings") else None
        hotel_name = booking_data["hotelBookings"][0].get("hotel")['name'] if booking_data.get("hotel") else None
        address = booking_data["hotelBookings"][0].get("hotel")['chainCode'] if booking_data.get("hotel") else None
        checkin = booking_data["hotelBookings"][0].get("hotelOffers")['checkInDate'] if booking_data.get("hotelOffers") else None
        price_total = booking_data["hotelBookings"][0].get("hotelOffers")['price']['total'] if booking_data.get("hotelOffers") else None
        currency = booking_data["hotelBookings"][0].get("hotelOffers")['price']['currency'] if booking_data.get("hotelOffers") else None

        if not booking_id or not status:
            return BookingResult(
                success=False,
                error_message="incomplete_booking_data"
            ).model_dump()

        return BookingResult(
            success=True,
            booking_id=booking_id,
            status=status,
            hotel_name = hotel_name,
            address = address,
            checkin = checkin,
            price_total = price_total,
            currency = currency,
        ).model_dump()

    except Exception as e:
        return BookingResult(
            success=False,
            error_message=f"parsing_error: {str(e)}"
        ).model_dump()
