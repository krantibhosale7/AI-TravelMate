# AI TravelMate ✈️

**Personalized Travel Itinerary Planner**

AI TravelMate is a web-based travel planning application that helps users create and manage day-wise trip plans. Users enter a destination, trip duration, budget preference, travel style and number of travellers. The backend generates destination-aware itinerary suggestions using predefined place lists and rule-based templates, and stores trip records in Supabase.

## Project Links

| Resource | Link |
|---|---|
| **Demo Video** | https://drive.google.com/file/d/1qVlianeO8BFYgsXyRiIBKFLvvcc58zH6/view?usp=drivesdk |
| **GitHub Repository** | [AI TravelMate on GitHub](https://github.com/krantibhosale7/AI-TravelMate) |
| **Project Documentation** | [Open the Project Documentation (PDF)](docs/AI_TravelMate_Project_Documentation.pdf) |


## Features

- Create trips using destination, duration, budget, travel style and traveller count.
- Generate day-wise itinerary suggestions for morning, afternoon and evening.
- Use destination-specific place lists for supported destinations.
- Apply one of five travel-style templates: Adventure, Relaxation, Culture & History, Nature, and Food & Shopping.
- Save and retrieve trips using Supabase.
- View, edit and delete saved trips.
- View a dashboard summary based on saved trip records.

## Technology Stack

**Frontend:** React.js, Vite, JavaScript, HTML and CSS  
**Backend:** Python and FastAPI  
**Database:** Supabase (PostgreSQL)  
**Configuration:** python-dotenv  

## How It Works

1. The user enters trip details in the React frontend.
2. The frontend sends an HTTP request to the FastAPI backend.
3. FastAPI validates the request and generates an itinerary using destination data and travel-style templates.
4. The backend stores the trip details and itinerary in Supabase.
5. The frontend displays the itinerary and allows the user to view, update or delete saved trips.

## Itinerary Generation Note

The current implementation is **rule-based and destination-aware**; it does not currently call a generative AI model. A predefined place list is used for supported destinations. Other destinations receive generic destination-labelled suggestions. Budget and traveller count are saved as trip details, while the current itinerary text is selected using destination and travel style.

## Project Structure

```text
AI-TravelMate/
├── backend/
│   └── main.py
├── frontend/
│   ├── public/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docs/
│   ├── AI_TravelMate_Project_Documentation.pdf
│   └── AI_TravelMate_Project_Documentation.docx
├── requirements.txt
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/krantibhosale7/AI-TravelMate.git
cd AI-TravelMate
```

### 2. Configure the backend

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file in the project root with your Supabase project credentials:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
```

Do not commit `.env` or expose database credentials. The Supabase project must contain the `trips` table expected by the backend.

Start the backend from the project root:

```bash
python -m uvicorn backend.main:app --reload --port 8001
```

Backend API documentation: `http://127.0.0.1:8001/docs`

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL shown by Vite, usually `http://localhost:5173`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API status and database configuration status |
| POST | `/plan-trip` | Generate and save a trip |
| GET | `/my-trips` | Retrieve saved trips |
| PUT | `/my-trips/{trip_id}` | Update a saved trip |
| DELETE | `/my-trips/{trip_id}` | Delete a saved trip |

## Limitations and Future Scope

The current version does not include user authentication, live weather, live hotel or transport information, map integration or a generative AI model. Future improvements may include these features, budget-based cost estimation, user-specific trip access and online deployment.

## Security Reminder

Keep `.env`, private credentials, local virtual environments, `node_modules`, build output and local trip-history files out of the public repository.
