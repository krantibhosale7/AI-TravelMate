# AI TravelMate ✈️

**Personalized Travel Itinerary Planner**

AI TravelMate is a web-based travel planning application that helps users plan trips by selecting a destination, duration, budget, travel style, and number of travelers.

It generates destination-aware itineraries and allows users to manage their saved trips.

## Features

- Create and plan trips
- Generate destination-aware itineraries
- Choose different travel styles
- Select trip duration and budget
- View saved trips
- Edit existing trips
- Delete trips
- Store trip information using Supabase

## Technologies Used

**Frontend**
- React.js
- Vite
- HTML
- CSS
- JavaScript

**Backend**
- Python
- FastAPI

**Database**
- Supabase

## How It Works

1. Users enter their travel details.
2. The frontend sends the information to the FastAPI backend.
3. The backend generates a destination-aware itinerary using predefined, rule-based suggestions.
4. Trip details and itineraries are stored in Supabase.
5. Users can view, update, and delete their saved trips.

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
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/krantibhosale7/AI-TravelMate.git
cd AI-TravelMate
```

### 2. Backend Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root containing your Supabase credentials:

```text
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

Start the backend:

```bash
python -m uvicorn backend.main:app --reload --port 8001
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite, usually:

```text
http://localhost:5173
```

## Future Scope

- Integration with a generative AI model
- User authentication
- Live weather information
- Hotel and transport recommendations

## Project Information

**Project Name:** AI TravelMate  
**Project Type:** Web Application  
**Purpose:** Personalized Travel Planning

