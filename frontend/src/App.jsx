
import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8001";

function App() {
  const [page, setPage] = useState("home");

  const [destination, setDestination] = useState("");
  const [days, setDays] = useState(3);
  const [budget, setBudget] = useState("Moderate");
  const [style, setStyle] = useState("Adventure");
  const [travelers, setTravelers] = useState(1);

  const [loading, setLoading] = useState(false);
  const [loadingTrips, setLoadingTrips] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [editingTrip, setEditingTrip] = useState(null);
  const [savingEdit, setSavingEdit] = useState(false);

  const [result, setResult] = useState(null);
  const [trips, setTrips] = useState([]);
  const [error, setError] = useState("");
  const [tripError, setTripError] = useState("");
  const [message, setMessage] = useState("");

  async function fetchTrips() {
    setLoadingTrips(true);
    setTripError("");

    try {
      const response = await fetch(`${API}/my-trips`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load saved trips.");
      }

      setTrips(data.trips || []);
    } catch (err) {
      setTripError(
        err.message || "Could not connect to the backend."
      );
    } finally {
      setLoadingTrips(false);
    }
  }

  useEffect(() => {
    fetchTrips();
  }, []);

  function navigateTo(selectedPage) {
    setPage(selectedPage);
    setMessage("");
    setError("");

    if (selectedPage === "trips" || selectedPage === "dashboard") {
      fetchTrips();
    }

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    setMessage("");

    try {
      const response = await fetch(`${API}/plan-trip`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          destination,
          days: Number(days),
          budget,
          style,
          travelers: Number(travelers),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to create trip.");
      }

      if (data.error) {
        throw new Error(data.error);
      }

      setResult(data);
      await fetchTrips();
    } catch (err) {
      setError(
        err.message || "Could not connect to the TravelMate backend."
      );
    } finally {
      setLoading(false);
    }
  }

  function startEditing(trip) {
    setEditingTrip({
      id: trip.id,
      destination: trip.destination || "",
      days: trip.days || 1,
      budget: trip.budget || "Moderate",
      style: trip.travel_style || "Adventure",
      travelers: trip.travelers || 1,
    });
    setTripError("");
    setMessage("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function cancelEditing() {
    setEditingTrip(null);
    setTripError("");
  }

  async function handleUpdateTrip(e) {
    e.preventDefault();

    if (!editingTrip) return;

    setSavingEdit(true);
    setTripError("");
    setMessage("");

    try {
      const response = await fetch(
        `${API}/my-trips/${editingTrip.id}`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            destination: editingTrip.destination,
            days: Number(editingTrip.days),
            budget: editingTrip.budget,
            style: editingTrip.style,
            travelers: Number(editingTrip.travelers),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to update trip.");
      }

      setMessage("Your trip was updated successfully.");
      setEditingTrip(null);
      await fetchTrips();
    } catch (err) {
      setTripError(err.message || "Could not update this trip.");
    } finally {
      setSavingEdit(false);
    }
  }

  async function deleteTrip(id) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this saved trip?"
    );

    if (!confirmed) return;

    setDeletingId(id);
    setTripError("");
    setMessage("");

    try {
      const response = await fetch(`${API}/my-trips/${id}`, {
        method: "DELETE",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to delete trip.");
      }

      setTrips((previousTrips) =>
        previousTrips.filter((trip) => trip.id !== id)
      );

      setMessage("Your trip was deleted successfully.");
    } catch (err) {
      setTripError(err.message || "Could not delete this trip.");
    } finally {
      setDeletingId(null);
    }
  }

  const totalTravelers = trips.reduce(
    (total, trip) => total + Number(trip.travelers || 0),
    0
  );

  const destinationsCount = new Set(
    trips.map((trip) => trip.destination?.toLowerCase())
  ).size;

  const budgetCount = {
    Budget: trips.filter((trip) => trip.budget === "Budget").length,
    Moderate: trips.filter((trip) => trip.budget === "Moderate").length,
    Luxury: trips.filter((trip) => trip.budget === "Luxury").length,
  };

  function formatDate(date) {
    if (!date) return "Date unavailable";

    return new Date(date).toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  }

  function TripCard({ trip }) {
    return (
      <article className="saved-trip-card">
        <div className="saved-trip-top">
          <span className="trip-icon">✈</span>
          <span className="trip-date">{formatDate(trip.created_at)}</span>
        </div>

        <h3>{trip.destination}</h3>

        <p className="trip-style">{trip.travel_style} trip</p>

        <div className="trip-details">
          <span>🗓️ {trip.days} days</span>
          <span>👥 {trip.travelers} travellers</span>
          <span>💰 {trip.budget}</span>
        </div>

        <div className="saved-trip-actions">
          <button
            className="view-trip-btn"
            onClick={() => {
              setResult({
                ...trip,
                style: trip.travel_style,
                note: "This itinerary was retrieved from your saved trips.",
              });
              setPage("planner");
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
          >
            View Itinerary
          </button>

          <button
            className="secondary-btn"
            onClick={() => startEditing(trip)}
            disabled={savingEdit}
            aria-label={`Edit trip to ${trip.destination}`}
          >
            Edit
          </button>

          <button
            className="delete-trip-btn"
            onClick={() => deleteTrip(trip.id)}
            disabled={deletingId === trip.id}
            aria-label={`Delete trip to ${trip.destination}`}
          >
            {deletingId === trip.id ? "Deleting..." : "Delete"}
          </button>
        </div>
      </article>
    );
  }

  return (
    <div className="app">
      <nav className="navbar">
        <button className="brand" onClick={() => navigateTo("home")}>
          ✦ TravelMate
        </button>

        <div className="nav-links">
          <button
            className={page === "home" ? "active" : ""}
            onClick={() => navigateTo("home")}
          >
            Home
          </button>

          <button
            className={page === "planner" ? "active" : ""}
            onClick={() => navigateTo("planner")}
          >
            Plan a Trip
          </button>

          <button
            className={page === "trips" ? "active" : ""}
            onClick={() => navigateTo("trips")}
          >
            My Trips
          </button>

          <button
            className={page === "dashboard" ? "active" : ""}
            onClick={() => navigateTo("dashboard")}
          >
            Dashboard
          </button>

          <button
            className={page === "about" ? "active" : ""}
            onClick={() => navigateTo("about")}
          >
            About
          </button>
        </div>

        <span className="nav-tag">YOUR TRAVEL COMPANION</span>
      </nav>

      <main>
        {page === "home" && (
          <>
            <section className="hero">
              <div className="hero-content">
                <span className="eyebrow">
                  ✦ YOUR NEXT ADVENTURE STARTS HERE
                </span>

                <h1>
                  Travel more.
                  <br />
                  <span>Worry less.</span>
                </h1>

                <p>
                  Discover new destinations and create personalized travel
                  plans based on your budget, travel style and preferences.
                  Your next adventure starts here.
                </p>

                <button
                  className="primary-btn"
                  onClick={() => navigateTo("planner")}
                >
                  Plan My Trip ↗
                </button>

                <div className="hero-stats">
                  <div>
                    <strong>01</strong>
                    <small>Choose destination</small>
                  </div>

                  <div>
                    <strong>02</strong>
                    <small>Set preferences</small>
                  </div>

                  <div>
                    <strong>03</strong>
                    <small>Explore your plan</small>
                  </div>
                </div>
              </div>

              <div className="hero-art">
                <div className="sun"></div>
                <div className="mountain mountain-one"></div>
                <div className="mountain mountain-two"></div>

                <div className="travel-card">
                  <span>✈ YOUR JOURNEY</span>
                  <h3>
                    Somewhere
                    <br />
                    wonderful.
                  </h3>
                  <p>New memories are waiting.</p>
                </div>
              </div>
            </section>

            <section className="home-overview">
              <div className="section-heading">
                <span className="eyebrow">✦ YOUR TRAVEL SPACE</span>
                <h2>Your journeys, all in one place</h2>
                <p>Plan new adventures or revisit your saved trips.</p>
              </div>

              <div className="home-action-grid">
                <button onClick={() => navigateTo("planner")}>
                  <span>🧭</span>
                  <h3>Plan a Trip</h3>
                  <p>Create a day-wise travel itinerary.</p>
                  <strong>Start planning ↗</strong>
                </button>

                <button onClick={() => navigateTo("trips")}>
                  <span>🧳</span>
                  <h3>My Trips</h3>
                  <p>View and manage your saved trips.</p>
                  <strong>Explore trips ↗</strong>
                </button>

                <button onClick={() => navigateTo("dashboard")}>
                  <span>📊</span>
                  <h3>Dashboard</h3>
                  <p>See an overview of your travel activity.</p>
                  <strong>View dashboard ↗</strong>
                </button>
              </div>
            </section>

            <section className="features">
              <div className="section-heading">
                <span className="eyebrow">✦ MADE FOR YOUR JOURNEY</span>
                <h2>Everything in one place</h2>
              </div>

              <div className="feature-grid">
                <article>
                  <span>🧭</span>
                  <h3>Personalized Planning</h3>
                  <p>
                    Build travel plans around your interests and preferences.
                  </p>
                </article>

                <article>
                  <span>💰</span>
                  <h3>Budget Awareness</h3>
                  <p>
                    Organize your travel preferences around your budget.
                  </p>
                </article>

                <article>
                  <span>🗓️</span>
                  <h3>Day-wise Itinerary</h3>
                  <p>
                    Organize activities into a clear daily travel schedule.
                  </p>
                </article>
              </div>
            </section>
          </>
        )}

        {page === "planner" && (
          <section className="planner page-section">
            <div className="section-heading">
              <span className="eyebrow">✦ LET'S GET STARTED</span>
              <h2>Build your next adventure</h2>
              <p>Tell us what your ideal trip looks like.</p>
            </div>

            <form className="planner-form" onSubmit={handleSubmit}>
              <label>
                Destination
                <input
                  required
                  placeholder="Where do you want to go?"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                />
              </label>

              <div className="form-grid">
                <label>
                  Number of days
                  <input
                    type="number"
                    min="1"
                    max="15"
                    required
                    value={days}
                    onChange={(e) => setDays(e.target.value)}
                  />
                </label>

                <label>
                  Number of travellers
                  <input
                    type="number"
                    min="1"
                    max="20"
                    required
                    value={travelers}
                    onChange={(e) => setTravelers(e.target.value)}
                  />
                </label>

                <label>
                  Budget
                  <select
                    value={budget}
                    onChange={(e) => setBudget(e.target.value)}
                  >
                    <option>Budget</option>
                    <option>Moderate</option>
                    <option>Luxury</option>
                  </select>
                </label>

                <label>
                  Travel style
                  <select
                    value={style}
                    onChange={(e) => setStyle(e.target.value)}
                  >
                    <option>Adventure</option>
                    <option>Relaxation</option>
                    <option>Culture & History</option>
                    <option>Nature</option>
                    <option>Food & Shopping</option>
                  </select>
                </label>
              </div>

              <button
                className="primary-btn submit-btn"
                type="submit"
                disabled={loading}
              >
                {loading ? "Creating your trip..." : "Create My Trip ✦"}
              </button>
            </form>

            {error && <div className="error-box">⚠ {error}</div>}

            {result && (
              <div className="result-section">
                <div className="result-heading">
                  <span className="eyebrow">✦ YOUR TRAVEL PLAN</span>
                  <h2>{result.destination} Adventure</h2>
                  <p>
                    {result.days} days · {result.travelers} travellers ·{" "}
                    {result.budget} budget ·{" "}
                    {result.travel_style || result.style}
                  </p>
                </div>

                {result.itinerary?.map((day) => (
                  <article className="day-card" key={day.day}>
                    <h3>Day {day.day}</h3>

                    <div className="activity">
                      <span>🌅 Morning</span>
                      <p>{day.morning}</p>
                    </div>

                    <div className="activity">
                      <span>☀️ Afternoon</span>
                      <p>{day.afternoon}</p>
                    </div>

                    <div className="activity">
                      <span>🌙 Evening</span>
                      <p>{day.evening}</p>
                    </div>
                  </article>
                ))}

                <p className="result-note">
                  ℹ️ {result.note || "Your saved travel itinerary."}
                </p>

                <button
                  className="secondary-btn"
                  onClick={() => {
                    setResult(null);
                    setDestination("");
                    setPage("planner");
                  }}
                >
                  Plan Another Trip
                </button>
              </div>
            )}
          </section>
        )}

        {page === "trips" && (
          <section className="page-section trips-page">
            <div className="section-heading">
              <span className="eyebrow">✦ YOUR TRAVEL COLLECTION</span>
              <h2>My Trips</h2>
              <p>All your saved adventures in one place.</p>
            </div>

            {message && <div className="success-box">✓ {message}</div>}
            {tripError && <div className="error-box">⚠ {tripError}</div>}

            {editingTrip && (
              <form className="planner-form edit-trip-form" onSubmit={handleUpdateTrip}>
                <div className="section-heading">
                  <span className="eyebrow">✦ UPDATE YOUR JOURNEY</span>
                  <h2>Edit Trip</h2>
                  <p>Change your trip details and save your updates.</p>
                </div>

                  <label>
                    Destination
                    <input
                      required
                      maxLength="150"
                      value={editingTrip.destination}
                      onChange={(e) =>
                        setEditingTrip({
                          ...editingTrip,
                          destination: e.target.value,
                        })
                      }
                    />
                  </label>

                  <div className="form-grid">
                    <label>
                      Number of days
                      <input
                        type="number"
                        min="1"
                        max="15"
                        required
                        value={editingTrip.days}
                        onChange={(e) =>
                          setEditingTrip({
                            ...editingTrip,
                            days: e.target.value,
                          })
                        }
                      />
                    </label>

                    <label>
                      Number of travellers
                      <input
                        type="number"
                        min="1"
                        max="20"
                        required
                        value={editingTrip.travelers}
                        onChange={(e) =>
                          setEditingTrip({
                            ...editingTrip,
                            travelers: e.target.value,
                          })
                        }
                      />
                    </label>

                    <label>
                      Budget
                      <select
                        value={editingTrip.budget}
                        onChange={(e) =>
                          setEditingTrip({
                            ...editingTrip,
                            budget: e.target.value,
                          })
                        }
                      >
                        <option>Budget</option>
                        <option>Moderate</option>
                        <option>High</option>
                        <option>Luxury</option>
                      </select>
                    </label>

                    <label>
                      Travel style
                      <select
                        value={editingTrip.style}
                        onChange={(e) =>
                          setEditingTrip({
                            ...editingTrip,
                            style: e.target.value,
                          })
                        }
                      >
                        <option>Adventure</option>
                        <option>Relaxation</option>
                        <option>Culture &amp; History</option>
                        <option>Nature</option>
                        <option>Food &amp; Shopping</option>
                      </select>
                    </label>
                  </div>

                  <div className="saved-trip-actions">
                    <button
                      className="primary-btn"
                      type="submit"
                      disabled={savingEdit}
                    >
                      {savingEdit ? "Saving Changes..." : "Save Changes"}
                    </button>

                    <button
                      className="secondary-btn"
                      type="button"
                      onClick={cancelEditing}
                      disabled={savingEdit}
                    >
                      Cancel
                    </button>
                  </div>
              </form>
            )}

            <div className="trips-toolbar">
              <span>
                <strong>{trips.length}</strong> saved{" "}
                {trips.length === 1 ? "trip" : "trips"}
              </span>

              <button
                className="secondary-btn"
                onClick={fetchTrips}
                disabled={loadingTrips}
              >
                {loadingTrips ? "Refreshing..." : "↻ Refresh"}
              </button>
            </div>

            {loadingTrips ? (
              <div className="empty-state">
                <span>⏳</span>
                <h3>Loading your trips...</h3>
              </div>
            ) : trips.length === 0 ? (
              <div className="empty-state">
                <span>🧳</span>
                <h3>No saved trips yet</h3>
                <p>Your next adventure is waiting to be planned.</p>
                <button
                  className="primary-btn"
                  onClick={() => navigateTo("planner")}
                >
                  Plan Your First Trip ↗
                </button>
              </div>
            ) : (
              <div className="saved-trips-grid">
                {trips.map((trip) => (
                  <TripCard key={trip.id} trip={trip} />
                ))}
              </div>
            )}

            <button
              className="primary-btn trips-create-btn"
              onClick={() => navigateTo("planner")}
            >
              + Create New Trip
            </button>
          </section>
        )}

        {page === "dashboard" && (
          <section className="page-section dashboard-page">
            <div className="section-heading">
              <span className="eyebrow">✦ YOUR TRAVEL OVERVIEW</span>
              <h2>Dashboard</h2>
              <p>A snapshot of your saved travel activity.</p>
            </div>

            {tripError && <div className="error-box">⚠ {tripError}</div>}

            <div className="dashboard-grid">
              <article className="stat-card">
                <span>🧳</span>
                <p>Total saved trips</p>
                <h3>{loadingTrips ? "..." : trips.length}</h3>
              </article>

              <article className="stat-card">
                <span>📍</span>
                <p>Unique destinations</p>
                <h3>{loadingTrips ? "..." : destinationsCount}</h3>
              </article>

              <article className="stat-card">
                <span>👥</span>
                <p>Total traveller places</p>
                <h3>{loadingTrips ? "..." : totalTravelers}</h3>
              </article>

              <article className="stat-card">
                <span>🌍</span>
                <p>Total planned days</p>
                <h3>
                  {loadingTrips
                    ? "..."
                    : trips.reduce(
                        (total, trip) => total + Number(trip.days || 0),
                        0
                      )}
                </h3>
              </article>
            </div>

            <div className="dashboard-content">
              <article className="dashboard-panel">
                <h3>Budget preferences</h3>
                <p className="panel-subtitle">
                  Distribution of your saved trips by budget.
                </p>

                {Object.entries(budgetCount).map(([name, count]) => (
                  <div className="budget-row" key={name}>
                    <div className="budget-label">
                      <span>{name}</span>
                      <strong>{count}</strong>
                    </div>

                    <div className="budget-track">
                      <div
                        className="budget-fill"
                        style={{
                          width:
                            trips.length === 0
                              ? "0%"
                              : `${(count / trips.length) * 100}%`,
                        }}
                      ></div>
                    </div>
                  </div>
                ))}
              </article>

              <article className="dashboard-panel">
                <h3>Recent trips</h3>
                <p className="panel-subtitle">
                  Your latest saved travel plans.
                </p>

                {trips.slice(0, 4).length === 0 ? (
                  <p>No trips to show yet.</p>
                ) : (
                  trips.slice(0, 4).map((trip) => (
                    <div className="recent-trip" key={trip.id}>
                      <span>✈</span>
                      <div>
                        <strong>{trip.destination}</strong>
                        <small>
                          {trip.days} days · {formatDate(trip.created_at)}
                        </small>
                      </div>
                    </div>
                  ))
                )}

                <button
                  className="text-btn"
                  onClick={() => navigateTo("trips")}
                >
                  View all trips →
                </button>
              </article>
            </div>

            <button
              className="secondary-btn"
              onClick={fetchTrips}
              disabled={loadingTrips}
            >
              ↻ Refresh Dashboard
            </button>
          </section>
        )}

        {page === "about" && (
          <section className="page-section about-page">
            <div className="section-heading">
              <span className="eyebrow">✦ GET TO KNOW US</span>
              <h2>About TravelMate</h2>
              <p>Your travel planning companion.</p>
            </div>

            <article className="about-card">
              <div className="about-symbol">✈</div>
              <h3>Travel smarter. Explore further.</h3>
              <p>
                TravelMate is a personalized travel itinerary planning
                application that helps users organize trips according to their
                destination, duration, budget, travel style and group size.
              </p>
              <p>
                The application uses a React frontend, a FastAPI backend and
                Supabase for storing and retrieving saved travel plans.
              </p>
            </article>

            <div className="about-tech-grid">
              <article>
                <span>⚛️</span>
                <h3>React</h3>
                <p>Interactive user interface.</p>
              </article>

              <article>
                <span>⚡</span>
                <h3>FastAPI</h3>
                <p>Backend API and itinerary logic.</p>
              </article>

              <article>
                <span>☁️</span>
                <h3>Supabase</h3>
                <p>Cloud database for saved trips.</p>
              </article>
            </div>

            <p className="about-note">
              Project prototype: itinerary suggestions are currently
              generated using rule-based logic.
            </p>
          </section>
        )}
      </main>

      <footer>
        ✦ TravelMate · Your journey, thoughtfully planned.
      </footer>
    </div>
  );
}

export default App;
