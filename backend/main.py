
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from supabase import create_client, Client

load_dotenv()

app = FastAPI(title="AI TravelMate API", version="1.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client | None = None

if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


class TripRequest(BaseModel):
    destination: str = Field(min_length=1, max_length=150)
    days: int = Field(default=3, ge=1, le=15)
    budget: str = "Moderate"
    style: str = "Adventure"
    travelers: int = Field(default=1, ge=1, le=20)


# Destination-specific places and experiences
DESTINATIONS = {
    "goa": [
        "Baga Beach",
        "Fort Aguada",
        "Dudhsagar Waterfalls",
        "Anjuna Flea Market",
        "Basilica of Bom Jesus",
        "Calangute Beach",
        "Chapora Fort",
        "Fontainhas",
        "Colva Beach"
    ],

    "mumbai": [
        "Gateway of India",
        "Marine Drive",
        "Elephanta Caves",
        "Juhu Beach",
        "Chhatrapati Shivaji Maharaj Terminus",
        "Siddhivinayak Temple",
        "Bandra Bandstand",
        "Crawford Market",
        "Haji Ali Dargah"
    ],

    "pune": [
        "Shaniwar Wada",
        "Aga Khan Palace",
        "Sinhagad Fort",
        "Dagdusheth Halwai Ganpati Temple",
        "Lal Mahal",
        "Parvati Hill",
        "Raja Dinkar Kelkar Museum",
        "FC Road",
        "Khadakwasla Dam"
    ],

    "manali": [
        "Solang Valley",
        "Hadimba Temple",
        "Rohtang Pass",
        "Old Manali",
        "Mall Road",
        "Jogini Waterfall",
        "Vashisht Hot Springs",
        "Manu Temple",
        "Atal Tunnel"
    ],

    "lonavala": [
        "Tiger Point",
        "Bhushi Dam",
        "Karla Caves",
        "Lohagad Fort",
        "Pawna Lake",
        "Lion's Point",
        "Bhaja Caves",
        "Rajmachi Fort",
        "Lonavala Lake"
    ],

    "jaipur": [
        "Amber Fort",
        "Hawa Mahal",
        "City Palace",
        "Jantar Mantar",
        "Jal Mahal",
        "Nahargarh Fort",
        "Albert Hall Museum",
        "Johari Bazaar",
        "Birla Mandir"
    ],

    "delhi": [
        "India Gate",
        "Red Fort",
        "Qutub Minar",
        "Humayun's Tomb",
        "Lotus Temple",
        "Akshardham Temple",
        "Chandni Chowk",
        "National Museum",
        "Lodhi Garden"
    ],

    "agra": [
        "Taj Mahal",
        "Agra Fort",
        "Mehtab Bagh",
        "Fatehpur Sikri",
        "Itmad-ud-Daulah",
        "Akbar's Tomb",
        "Kinari Bazaar",
        "Jama Masjid",
        "Sadar Bazaar"
    ],

    "kerala": [
        "Alleppey Backwaters",
        "Munnar Tea Gardens",
        "Fort Kochi",
        "Periyar Wildlife Sanctuary",
        "Varkala Beach",
        "Athirappilly Waterfalls",
        "Kovalam Beach",
        "Mattancherry Palace",
        "Kumarakom"
    ],

    "hyderabad": [
        "Charminar",
        "Golconda Fort",
        "Ramoji Film City",
        "Hussain Sagar Lake",
        "Chowmahalla Palace",
        "Salar Jung Museum",
        "Laad Bazaar",
        "Birla Mandir",
        "Qutb Shahi Tombs"
    ],

    "bengaluru": [
        "Lalbagh Botanical Garden",
        "Bangalore Palace",
        "Cubbon Park",
        "ISKCON Temple",
        "Vidhana Soudha",
        "Bannerghatta National Park",
        "Commercial Street",
        "Tipu Sultan's Summer Palace",
        "Ulsoor Lake"
    ],

    "ooty": [
        "Ooty Botanical Garden",
        "Ooty Lake",
        "Doddabetta Peak",
        "Rose Garden",
        "Pykara Falls",
        "Tea Museum",
        "Avalanche Lake",
        "Emerald Lake",
        "Nilgiri Mountain Railway"
    ],

    "shimla": [
        "The Ridge",
        "Mall Road",
        "Jakhoo Temple",
        "Kufri",
        "Christ Church",
        "Viceregal Lodge",
        "Green Valley",
        "Chadwick Falls",
        "Scandal Point"
    ],

    "varanasi": [
        "Dashashwamedh Ghat",
        "Kashi Vishwanath Temple",
        "Assi Ghat",
        "Sarnath",
        "Manikarnika Ghat",
        "Ramnagar Fort",
        "Banaras Hindu University",
        "Tulsi Manas Temple",
        "Ganga Riverfront"
    ]
}


# Activities change according to the selected travel style
STYLE_ACTIONS = {
    "Adventure": "Explore {} and enjoy nearby outdoor experiences",

    "Relaxation": "Enjoy a peaceful and relaxing visit to {}",

    "Culture & History": "Discover the culture and history of {}",

    "Nature": "Enjoy the natural beauty and scenery of {}",

    "Food & Shopping": "Explore local food and shopping around {}"
}


def generate_itinerary(destination: str, days: int, style: str):
    destination_key = destination.strip().lower()

    places = DESTINATIONS.get(
        destination_key,
        [
            f"popular attractions in {destination}",
            f"local markets in {destination}",
            f"scenic spots in {destination}",
            f"historical places in {destination}",
            f"local food areas in {destination}",
            f"famous landmarks in {destination}",
            f"parks and gardens in {destination}",
            f"cultural attractions in {destination}",
            f"nearby sightseeing spots in {destination}"
        ]
    )

    action = STYLE_ACTIONS.get(
        style,
        STYLE_ACTIONS["Adventure"]
    )

    itinerary = []

    for day in range(1, days + 1):
        start = (day - 1) * 3

        itinerary.append({
            "day": day,
            "morning": action.format(places[start % len(places)]),
            "afternoon": action.format(places[(start + 1) % len(places)]),
            "evening": action.format(places[(start + 2) % len(places)])
        })

    return itinerary


@app.get("/")
def home():
    return {
        "message": "AI TravelMate API is running!",
        "database_connected": supabase is not None
    }


@app.post("/plan-trip")
def plan_trip(trip: TripRequest):
    destination = trip.destination.strip()

    if not destination:
        raise HTTPException(
            status_code=400,
            detail="Enter a destination."
        )

    if supabase is None:
        raise HTTPException(
            status_code=500,
            detail="Supabase configuration missing."
        )

    itinerary = generate_itinerary(
        destination,
        trip.days,
        trip.style
    )

    trip_data = {
        "destination": destination,
        "days": trip.days,
        "budget": trip.budget,
        "travel_style": trip.style,
        "travelers": trip.travelers,
        "itinerary": itinerary
    }

    try:
        response = (
            supabase.table("trips")
            .insert(trip_data)
            .execute()
        )

        saved_trip = response.data[0] if response.data else None

        return {
            **trip_data,
            "saved_to_database": saved_trip is not None,
            "trip_id": saved_trip.get("id") if saved_trip else None,
            "note": "Destination-aware itinerary generated using rule-based suggestions."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database save failed: {str(error)}"
        )


@app.get("/my-trips")
def get_my_trips():
    if supabase is None:
        raise HTTPException(
            status_code=500,
            detail="Supabase configuration missing."
        )

    try:
        response = (
            supabase.table("trips")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return {"trips": response.data}

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not fetch trips: {str(error)}"
        )


@app.put("/my-trips/{trip_id}")
def update_trip(trip_id: int, trip: TripRequest):
    if supabase is None:
        raise HTTPException(
            status_code=500,
            detail="Supabase configuration missing."
        )

    destination = trip.destination.strip()

    if not destination:
        raise HTTPException(
            status_code=400,
            detail="Enter a destination."
        )

    updated_data = {
        "destination": destination,
        "days": trip.days,
        "budget": trip.budget,
        "travel_style": trip.style,
        "travelers": trip.travelers,
        "itinerary": generate_itinerary(
            destination,
            trip.days,
            trip.style
        )
    }

    try:
        response = (
            supabase.table("trips")
            .update(updated_data)
            .eq("id", trip_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Trip not found."
            )

        return {
            "message": "Trip updated successfully!",
            "updated_trip": response.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not update trip: {str(error)}"
        )


@app.delete("/my-trips/{trip_id}")
def delete_trip(trip_id: int):
    if supabase is None:
        raise HTTPException(
            status_code=500,
            detail="Supabase configuration missing."
        )

    try:
        response = (
            supabase.table("trips")
            .delete()
            .eq("id", trip_id)
            .execute()
        )

        return {
            "message": "Trip deleted successfully",
            "deleted": response.data
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not delete trip: {str(error)}"
        )
