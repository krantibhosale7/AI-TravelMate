
import streamlit as st
import json
import os
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="TravelMate | Smart Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# PERSISTENT STORAGE
# ==================================================

HISTORY_FILE = "trip_history.json"


def load_trips():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_trips():
    try:
        temporary_file = HISTORY_FILE + ".tmp"

        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(
                st.session_state.trip_history,
                file,
                indent=4,
                ensure_ascii=False
            )

        os.replace(temporary_file, HISTORY_FILE)
        return True

    except OSError as error:
        st.error(f"Could not save trip history: {error}")
        return False


if "trip_history" not in st.session_state:
    st.session_state.trip_history = load_trips()

if "current_trip" not in st.session_state:
    st.session_state.current_trip = (
        st.session_state.trip_history[0]
        if st.session_state.trip_history else None
    )

if "page" not in st.session_state:
    st.session_state.page = "Home"

# ==================================================
# DESTINATION DATABASE
# ==================================================

DESTINATIONS = {
    "Goa": {
        "places": [
            "Baga Beach",
            "Fort Aguada",
            "Anjuna Beach",
            "Basilica of Bom Jesus",
            "Dudhsagar Waterfalls"
        ],
        "food": [
            "Goan Fish Curry",
            "Bebinca",
            "Prawn Curry"
        ],
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2"
    },

    "Manali": {
        "places": [
            "Solang Valley",
            "Hadimba Temple",
            "Mall Road",
            "Old Manali",
            "Atal Tunnel"
        ],
        "food": [
            "Siddu",
            "Dham",
            "Trout Fish"
        ],
        "image": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23"
    },

    "Jaipur": {
        "places": [
            "Hawa Mahal",
            "Amber Fort",
            "City Palace",
            "Jal Mahal",
            "Jantar Mantar"
        ],
        "food": [
            "Dal Baati Churma",
            "Ghewar",
            "Pyaaz Kachori"
        ],
        "image": "https://images.unsplash.com/photo-1599661046827-dacff0c0f09a"
    },

    "Mumbai": {
        "places": [
            "Gateway of India",
            "Marine Drive",
            "Elephanta Caves",
            "Juhu Beach",
            "Siddhivinayak Temple"
        ],
        "food": [
            "Vada Pav",
            "Pav Bhaji",
            "Misal Pav"
        ],
        "image": "https://images.unsplash.com/photo-1570168007204-dfb528c6958f"
    },

    "Pune": {
        "places": [
            "Shaniwar Wada",
            "Aga Khan Palace",
            "Sinhagad Fort",
            "Dagdusheth Ganpati Temple",
            "FC Road"
        ],
        "food": [
            "Misal Pav",
            "Mastani",
            "Maharashtrian Thali"
        ],
        "image": "https://images.unsplash.com/photo-1595658658481-d53d3f999875"
    }
}

DEFAULT_IMAGE = (
    "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b"
)

# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: linear-gradient(
        135deg,
        #f5f0ff 0%,
        #eee7ff 50%,
        #f8f5ff 100%
    );
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #28134f, #48247d);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #432078, #7650b8);
    padding: 35px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(66,32,120,0.18);
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
}

.hero p {
    color: white;
    font-size: 15px;
    opacity: 0.93;
}

.section-card {
    background: rgba(255,255,255,0.9);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e3d8fa;
    box-shadow: 0 5px 18px rgba(70,40,120,0.07);
    margin-bottom: 16px;
}

.stat-card {
    background: white;
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e5dcf8;
    box-shadow: 0 5px 18px rgba(70,40,120,0.07);
    text-align: center;
}

.stat-number {
    color: #6036a1;
    font-size: 30px;
    font-weight: 800;
}

.stat-label {
    color: #766b89;
    font-size: 13px;
}

h1, h2, h3 {
    color: #38205f;
}

.stButton > button {
    background: linear-gradient(90deg, #6840a6, #8961c8);
    color: white;
    border: none;
    border-radius: 11px;
    font-weight: 600;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #4e2b85, #7046b1);
    color: white;
    border: none;
}

div[data-testid="stForm"] {
    background: rgba(255,255,255,0.8);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e4d9f7;
}

[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #e5dcf8;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_places(destination):
    if destination in DESTINATIONS:
        return DESTINATIONS[destination]["places"]

    return [
        f"Popular attractions in {destination}",
        f"Famous landmarks in {destination}",
        f"Local markets in {destination}",
        f"Scenic locations in {destination}",
        f"Local cultural attractions in {destination}"
    ]


def get_food(destination):
    if destination in DESTINATIONS:
        return DESTINATIONS[destination]["food"]

    return [
        "Local specialities",
        "Traditional regional food",
        "Popular local snacks"
    ]


def get_image(destination):
    return DESTINATIONS.get(
        destination, {}
    ).get("image", DEFAULT_IMAGE)


def get_packing_list(style):
    common = [
        "Clothes and extra pair of clothes",
        "Toiletries",
        "Phone charger",
        "Power bank",
        "Personal identification",
        "Water bottle",
        "Basic first-aid supplies"
    ]

    extras = {
        "Adventure": [
            "Comfortable walking shoes",
            "Sunscreen",
            "Cap",
            "Reusable backpack"
        ],
        "Relaxation": [
            "Comfortable outfits",
            "Book or entertainment",
            "Sunglasses"
        ],
        "Culture & History": [
            "Comfortable shoes",
            "Camera",
            "Notebook"
        ],
        "Nature": [
            "Walking shoes",
            "Binoculars",
            "Rain jacket"
        ],
        "Food & Shopping": [
            "Shopping bag",
            "Camera",
            "Comfortable shoes"
        ]
    }

    return common + extras.get(style, [])


# ==================================================
# ITINERARY GENERATOR
# ==================================================

def generate_itinerary(
    destination,
    days,
    travellers,
    budget,
    style,
    transport
):

    places = get_places(destination)
    food = get_food(destination)

    budget_per_person = {
        "Budget": 1800,
        "Moderate": 3500,
        "Luxury": 6500
    }

    total = budget_per_person[budget] * days * travellers

    accommodation = int(total * 0.35)
    food_cost = int(total * 0.25)
    transport_cost = int(total * 0.25)

    activities = (
        total - accommodation - food_cost - transport_cost
    )

    day_plans = []

    for day in range(days):

        place1 = places[(day * 2) % len(places)]
        place2 = places[(day * 2 + 1) % len(places)]
        place3 = places[(day * 2 + 2) % len(places)]

        day_plans.append({
            "day": day + 1,

            "morning": (
                f"Start your day by visiting {place1}. "
                "Enjoy sightseeing and photography."
            ),

            "afternoon": (
                f"Explore {place2} and experience the local culture."
            ),

            "evening": (
                f"Spend your evening at {place3}. "
                "Enjoy local food and relax."
            )
        })

    return {
        "destination": destination,
        "days": days,
        "travellers": travellers,
        "budget": budget,
        "style": style,
        "transport": transport,
        "total": total,
        "accommodation": accommodation,
        "food_cost": food_cost,
        "transport_cost": transport_cost,
        "activities": activities,
        "food": food,
        "tip": (
            f"Carry comfortable clothes and plan your visits "
            f"around the weather in {destination}."
        ),
        "day_plans": day_plans,
        "packing": get_packing_list(style),
        "created": datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )
    }


# ==================================================
# PDF GENERATOR
# ==================================================

def create_pdf(trip):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TravelTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#6036A1"),
        alignment=1,
        fontSize=23,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "TravelHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#6036A1"),
        spaceBefore=12,
        spaceAfter=7
    )

    normal_style = styles["BodyText"]

    story = []

    story.append(Paragraph("TRAVELMATE", title_style))
    story.append(
        Paragraph(
            "Your Personalized Travel Itinerary",
            styles["Heading2"]
        )
    )
    story.append(Spacer(1, 15))

    details = [
        ["Destination", escape(str(trip["destination"]))],
        ["Duration", f'{trip["days"]} days'],
        ["Travellers", str(trip["travellers"])],
        ["Budget type", escape(str(trip["budget"]))],
        ["Travel style", escape(str(trip["style"]))],
        ["Transport", escape(str(trip["transport"]))],
        ["Estimated total", f'Rs. {trip["total"]:,}'],
        ["Created", escape(str(trip["created"]))]
    ]

    table = Table(details, colWidths=[130, 350])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eee5ff")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#39205f")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d9c9f2")),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(table)

    story.append(
        Paragraph("Your Day-wise Itinerary", heading_style)
    )

    for plan in trip["day_plans"]:

        story.append(
            Paragraph(f'Day {plan["day"]}', heading_style)
        )

        story.append(
            Paragraph(
                f'<b>Morning:</b> {escape(plan["morning"])}',
                normal_style
            )
        )

        story.append(Spacer(1, 5))

        story.append(
            Paragraph(
                f'<b>Afternoon:</b> {escape(plan["afternoon"])}',
                normal_style
            )
        )

        story.append(Spacer(1, 5))

        story.append(
            Paragraph(
                f'<b>Evening:</b> {escape(plan["evening"])}',
                normal_style
            )
        )

        story.append(Spacer(1, 10))

    story.append(
        Paragraph("Estimated Budget Breakdown", heading_style)
    )

    budget_data = [
        ["Category", "Estimated amount (Rs.)"],
        ["Accommodation", f'{trip["accommodation"]:,}'],
        ["Food", f'{trip["food_cost"]:,}'],
        ["Transportation", f'{trip["transport_cost"]:,}'],
        ["Activities", f'{trip["activities"]:,}'],
        ["Total", f'{trip["total"]:,}']
    ]

    budget_table = Table(
        budget_data,
        colWidths=[250, 230]
    )

    budget_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6036A1")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d9c9f2")),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(budget_table)

    story.append(
        Paragraph("Food Recommendations", heading_style)
    )

    story.append(
        Paragraph(
            escape(", ".join(trip["food"])),
            normal_style
        )
    )

    story.append(
        Paragraph("Travel Tip", heading_style)
    )

    story.append(
        Paragraph(
            escape(trip["tip"]),
            normal_style
        )
    )

    story.append(
        Paragraph("Packing Checklist", heading_style)
    )

    for item in trip["packing"]:
        story.append(
            Paragraph(f"• {escape(item)}", normal_style)
        )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated by TravelMate | Have a wonderful journey!",
            normal_style
        )
    )

    doc.build(story)

    buffer.seek(0)

    return buffer


# ==================================================
# DISPLAY TRIP
# ==================================================

def show_trip(trip):

    st.markdown(
        f"""
        <div class="section-card">
            <h2>✈️ Your trip to {escape(trip["destination"])}</h2>
            <p>{trip["days"]} days ·
            {trip["travellers"]} traveller(s) ·
            {escape(trip["budget"])} budget</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.image(
        get_image(trip["destination"]),
        use_container_width=True
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Duration", f'{trip["days"]} days')
    c2.metric("Travellers", trip["travellers"])
    c3.metric("Estimated budget", f'₹{trip["total"]:,}')

    st.divider()

    st.subheader("🗓️ Day-wise Itinerary")

    for plan in trip["day_plans"]:

        with st.expander(
            f'📍 Day {plan["day"]}',
            expanded=True
        ):

            st.markdown("**🌅 Morning**")
            st.write(plan["morning"])

            st.markdown("**☀️ Afternoon**")
            st.write(plan["afternoon"])

            st.markdown("**🌙 Evening**")
            st.write(plan["evening"])

    st.divider()

    st.subheader("💰 Estimated Budget Breakdown")

    budget_items = {
        "Accommodation": trip["accommodation"],
        "Food": trip["food_cost"],
        "Transportation": trip["transport_cost"],
        "Activities": trip["activities"]
    }

    for category, amount in budget_items.items():

        st.write(f"**{category}: ₹{amount:,}**")

        st.progress(
            amount / trip["total"] if trip["total"] else 0
        )

    st.success(
        f'Estimated total trip budget: ₹{trip["total"]:,}'
    )

    st.divider()

    st.subheader("🍽️ Food Recommendations")

    for item in trip["food"]:
        st.write(f"• {item}")

    st.subheader("💡 Travel Tip")
    st.info(trip["tip"])

    st.divider()

    st.subheader("🎒 Packing Checklist")
    st.caption("Tick the items as you pack them.")

    for i, item in enumerate(trip["packing"]):

        st.checkbox(
            item,
            key=f'packing_{trip["created"]}_{i}'
        )

    st.divider()

    st.subheader("📄 Download Your Itinerary")

    pdf_file = create_pdf(trip)

    st.download_button(
        label="⬇️ Download Trip PDF",
        data=pdf_file,
        file_name=(
            f'TravelMate_{trip["destination"].replace(" ", "_")}.pdf'
        ),
        mime="application/pdf",
        use_container_width=True
    )


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown("# ✈️ TravelMate")
    st.caption("Your journey, planned smarter.")
    st.divider()

    pages = [
        "Home",
        "Plan a Trip",
        "My Trips",
        "Dashboard",
        "About"
    ]

    icons = {
        "Home": "🏠",
        "Plan a Trip": "✈️",
        "My Trips": "📚",
        "Dashboard": "📊",
        "About": "ℹ️"
    }

    for page in pages:

        if st.button(
            f"{icons[page]}  {page}",
            use_container_width=True,
            key=f"nav_{page}"
        ):

            st.session_state.page = page
            st.rerun()

    st.divider()

    st.markdown("### 📚 Recent Trips")

    if st.session_state.trip_history:

        for trip in st.session_state.trip_history[:5]:

            st.caption(
                f'✈️ {trip["destination"]} · {trip["created"]}'
            )

    else:
        st.caption("Your generated trips will appear here.")

    st.divider()

    st.caption("Made with 💜 using Python & Streamlit")


# ==================================================
# HOME PAGE
# ==================================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>✈️ Welcome to TravelMate</h1>
        <p>Your personal travel planning companion.</p>
        <p>Discover destinations, plan itineraries and estimate
        your travel budget — all in one place.</p>
    </div>
    """, unsafe_allow_html=True)

    trips = st.session_state.trip_history

    total_trips = len(trips)

    destinations_count = len(
        set(t["destination"] for t in trips)
    )

    total_budget = sum(t["total"] for t in trips)

    a, b, c = st.columns(3)

    with a:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{total_trips}</div>
            <div class="stat-label">Trips Planned</div>
        </div>
        """, unsafe_allow_html=True)

    with b:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{destinations_count}</div>
            <div class="stat-label">Destinations Explored</div>
        </div>
        """, unsafe_allow_html=True)

    with c:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">₹{total_budget:,}</div>
            <div class="stat-label">Total Estimated Budget</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    st.subheader("🌍 Explore Popular Destinations")

    cols = st.columns(3)

    popular = ["Goa", "Manali", "Jaipur"]

    for i, destination in enumerate(popular):

        with cols[i]:

            st.image(
                get_image(destination),
                use_container_width=True
            )

            st.markdown(f"**{destination}**")

            if st.button(
                f"Plan a trip to {destination}",
                key=f"home_{destination}",
                use_container_width=True
            ):

                st.session_state.quick_destination = destination
                st.session_state.page = "Plan a Trip"
                st.rerun()

    st.divider()

    st.subheader("✨ What TravelMate Offers")

    f1, f2 = st.columns(2)

    with f1:

        st.markdown("""
        <div class="section-card">
            <h3>🗓️ Personalized Itineraries</h3>
            <p>Get day-wise morning, afternoon and evening plans.</p>
        </div>

        <div class="section-card">
            <h3>💰 Budget Estimation</h3>
            <p>View estimated accommodation, food, transport
            and activity costs.</p>
        </div>

        <div class="section-card">
            <h3>📄 PDF Downloads</h3>
            <p>Save your travel plan as a downloadable PDF.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:

        st.markdown("""
        <div class="section-card">
            <h3>🎒 Packing Checklist</h3>
            <p>Prepare for your trip with a handy checklist.</p>
        </div>

        <div class="section-card">
            <h3>📚 Trip History</h3>
            <p>Revisit your previously generated travel plans.</p>
        </div>

        <div class="section-card">
            <h3>🍽️ Food Recommendations</h3>
            <p>Discover popular local food options.</p>
        </div>
        """, unsafe_allow_html=True)

    if st.button(
        "✈️ Start Planning Your Trip",
        use_container_width=True
    ):

        st.session_state.page = "Plan a Trip"
        st.rerun()


# ==================================================
# PLAN A TRIP PAGE
# ==================================================

elif st.session_state.page == "Plan a Trip":

    st.markdown("""
    <div class="hero">
        <h1>🧭 Plan Your Next Adventure</h1>
        <p>Tell us your preferences and create your travel itinerary.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("travel_form"):

        destination_options = [
            "Goa",
            "Manali",
            "Jaipur",
            "Mumbai",
            "Pune",
            "Other"
        ]

        default_destination = st.session_state.get(
            "quick_destination", "Goa"
        )

        if default_destination not in destination_options:
            default_destination = "Goa"

        destination = st.selectbox(
            "📍 Choose your destination",
            destination_options,
            index=destination_options.index(default_destination)
        )

        custom_destination = ""

        if destination == "Other":

            custom_destination = st.text_input(
                "Enter your destination",
                placeholder="Example: Kerala"
            )

        col1, col2 = st.columns(2)

        with col1:

            days = st.number_input(
                "🗓️ Number of days",
                min_value=1,
                max_value=15,
                value=3
            )

            travellers = st.number_input(
                "👥 Number of travellers",
                min_value=1,
                max_value=20,
                value=2
            )

            budget = st.selectbox(
                "💰 Budget preference",
                ["Budget", "Moderate", "Luxury"]
            )

        with col2:

            style = st.selectbox(
                "✨ Travel style",
                [
                    "Adventure",
                    "Relaxation",
                    "Culture & History",
                    "Nature",
                    "Food & Shopping"
                ]
            )

            transport = st.selectbox(
                "🚗 Preferred transport",
                ["Any", "Flight", "Train", "Bus", "Car"]
            )

        submitted = st.form_submit_button(
            "✨ Generate My Travel Plan",
            use_container_width=True
        )

    if submitted:

        final_destination = (
            custom_destination.strip()
            if destination == "Other"
            else destination
        )

        if not final_destination:

            st.error("Please enter a destination.")

        else:

            new_trip = generate_itinerary(
                final_destination,
                int(days),
                int(travellers),
                budget,
                style,
                transport
            )

            st.session_state.trip_history.insert(0, new_trip)

            st.session_state.current_trip = new_trip

            save_trips()

            st.session_state.pop("quick_destination", None)

            st.success("Your travel itinerary has been generated!")

            st.rerun()

    if st.session_state.current_trip:

        st.divider()

        st.subheader("🎉 Your Generated Travel Plan")

        show_trip(st.session_state.current_trip)


# ==================================================
# MY TRIPS PAGE
# ==================================================

elif st.session_state.page == "My Trips":

    st.markdown("""
    <div class="hero">
        <h1>📚 My Trips</h1>
        <p>All your saved travel plans in one place.</p>
    </div>
    """, unsafe_allow_html=True)

    trips = st.session_state.trip_history

    if not trips:

        st.info(
            "You haven't planned any trips yet. "
            "Start planning your first adventure!"
        )

        if st.button("✈️ Plan My First Trip"):

            st.session_state.page = "Plan a Trip"
            st.rerun()

    else:

        st.write(f"**{len(trips)} trip(s) saved.**")

        trip_options = [
            f'{i + 1}. {trip["destination"]} — {trip["created"]}'
            for i, trip in enumerate(trips)
        ]

        selected_label = st.selectbox(
            "Select a trip to view",
            trip_options
        )

        selected_index = trip_options.index(selected_label)

        selected_trip = trips[selected_index]

        st.divider()

        show_trip(selected_trip)

        st.divider()

        if st.button("🗑️ Clear All Trip History"):

            st.session_state.trip_history = []
            st.session_state.current_trip = None

            save_trips()

            st.rerun()

        st.caption(
            "Your trip history is saved locally in trip_history.json."
        )


# ==================================================
# DASHBOARD PAGE
# ==================================================

elif st.session_state.page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>📊 Travel Dashboard</h1>
        <p>Your travel planning activity at a glance.</p>
    </div>
    """, unsafe_allow_html=True)

    trips = st.session_state.trip_history

    total_trips = len(trips)

    total_destinations = len(
        set(t["destination"] for t in trips)
    )

    total_budget = sum(t["total"] for t in trips)

    total_days = sum(t["days"] for t in trips)

    c1, c2 = st.columns(2)
    c3, c4 = st.columns(2)

    c1.metric("✈️ Total Trips", total_trips)
    c2.metric("🌍 Destinations", total_destinations)
    c3.metric("💰 Combined Estimated Budget", f"₹{total_budget:,}")
    c4.metric("🗓️ Total Travel Days", total_days)

    st.divider()

    st.subheader("🌎 Destination Summary")

    if trips:

        destination_counts = {}

        for trip in trips:

            name = trip["destination"]

            destination_counts[name] = (
                destination_counts.get(name, 0) + 1
            )

        st.bar_chart(destination_counts)

        st.subheader("💸 Estimated Budget by Trip")

        budget_data = {
            f'{trip["destination"]} ({i + 1})': trip["total"]
            for i, trip in enumerate(trips)
        }

        st.bar_chart(budget_data)

    else:

        st.info(
            "Your dashboard will show statistics "
            "after you generate your first trip."
        )


# ==================================================
# ABOUT PAGE
# ==================================================

elif st.session_state.page == "About":

    st.markdown("""
    <div class="hero">
        <h1>💜 About TravelMate</h1>
        <p>A personalized travel planning application.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🌍 Project Overview")

    st.write("""
    TravelMate is a travel itinerary planning application developed
    using Python and Streamlit.

    It helps users organize their trips based on destination,
    duration, number of travellers, budget preference and travel style.

    The application generates a structured day-wise itinerary,
    provides illustrative budget estimates, suggests local food
    options and creates a packing checklist.
    """)

    st.subheader("🎯 Project Objectives")

    objectives = [
        "Simplify the travel planning process.",
        "Generate personalized day-wise itineraries.",
        "Provide estimated travel budget breakdowns.",
        "Suggest food options and packing essentials.",
        "Allow users to download travel plans as PDF files.",
        "Maintain travel history between app restarts."
    ]

    for objective in objectives:
        st.write(f"✓ {objective}")

    st.subheader("🛠️ Technologies Used")

    technologies = [
        ("Python", "Core programming language"),
        ("Streamlit", "Interactive web application interface"),
        ("ReportLab", "PDF generation"),
        ("JSON", "Local trip history storage"),
        ("HTML & CSS", "Custom interface styling")
    ]

    for technology, description in technologies:

        st.markdown(
            f"**{technology}** — {description}"
        )

    st.subheader("⚙️ How It Works")

    st.write("""
    1. The user enters travel preferences.
    2. TravelMate processes the selected information.
    3. A rule-based itinerary is generated.
    4. Estimated costs and recommendations are displayed.
    5. Trip information is saved locally.
    6. The user can download the plan as a PDF.
    """)

    st.info(
        "TravelMate currently uses rule-based itinerary generation. "
        "Budget figures are illustrative estimates, not live travel prices. "
        "Destination images are illustrative."
    )

    st.divider()

    st.markdown("### ✈️ TravelMate")

    st.caption(
        "Plan smarter. Explore more. Travel better. 💜"
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.markdown(
    """
    <p style='text-align:center;color:#766b89;'>
    ✈️ TravelMate | Your journey, planned smarter 💜
    </p>
    """,
    unsafe_allow_html=True
)
