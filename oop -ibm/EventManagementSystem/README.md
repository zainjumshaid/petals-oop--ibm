# Petal Event Management System

A small Flask + HTML/CSS/JavaScript university project. It demonstrates OOP business logic without a database or file-based persistence. The Python lists and objects are the complete data store; restarting the server restores the sample events and clears bookings.

## Project architecture

- `backend/models/` contains the customer, abstract event, event categories, booking, and demo payment classes.
- `backend/sample_data.py` constructs twelve event objects at startup.
- `backend/event_manager.py` owns the booking rules: search, ticket limits, seat updates, booking creation, and cancellation.
- `backend/app.py` exposes JSON API endpoints and serves the four HTML pages.
- Root `app.py` exposes the Flask instance as Vercel's supported Python entrypoint; `vercel.json` includes the frontend files in the serverless function bundle.
- `frontend/` contains the four pages, shared stylesheet, and shared JavaScript. JavaScript renders the UI and calls the API; it does not calculate authoritative booking totals or change seat counts.

Flask connects the browser to Python through HTTP. The page JavaScript uses `fetch()` to call `/api/events` and `/api/bookings`, sending JSON for bookings. Flask passes these requests to `EventManager`, then sends the result back as JSON. The backend rechecks seats and calculates the price, even if the browser has already displayed an estimate.

## OOP concepts to present

- **Classes and objects / constructors:** model and manager classes create the runtime event, user, payment, and booking objects.
- **Encapsulation:** models store values in double-underscore attributes and expose validated properties. `EventManager` keeps its collections private.
- **Inheritance:** `Concert`, `Seminar`, and `Workshop` inherit from `EventRecord`, which inherits from abstract `Event`.
- **Abstraction:** `Event` is an `ABC` and declares the abstract `event_type()` contract. `EventRecord` supplies its one shared implementation, so the category classes do not implement or override behavior.
- **Composition:** a `Booking` contains its customer `User` and associated `Payment` objects.
- **Aggregation:** `EventManager` keeps references to event objects created by the sample-data factory; bookings also refer to these shared events.
- **Destructor:** `EventManager.__del__` illustrates Python cleanup. There are no external resources to close, and normal memory cleanup is handled by Python's garbage collector.

The abstract contract needs one implementation to make events instantiable. This is the only method implementation between the abstract `Event` and concrete categories; event categories do not override methods. The project does not use function overloading, subclass-specific method overriding, or polymorphic business behavior.

## Run in VS Code on Windows

Open the `EventManagementSystem` folder in VS Code, then run these PowerShell commands in its terminal:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m backend.app
```

If PowerShell blocks activation, use the VS Code terminal with Command Prompt, activate using `.venv\\Scripts\\activate.bat`, then run the remaining commands. Open <http://127.0.0.1:5000> in a browser. Stop the development server with Ctrl+C.

## Deploy on Vercel

The Vercel configuration expects the repository/project root to be the `EventManagementSystem` folder (the folder containing `app.py`, `vercel.json`, and `requirements.txt`). Vercel detects Flask from `requirements.txt`, loads the Flask instance from root `app.py`, and `vercel.json` ensures the `frontend/` files are bundled. The framework preset can remain **Flask** (or **Other** if Vercel does not detect it); leave the Build Command and Output Directory unset.

### Deploy through GitHub

1. Create a GitHub repository and push the contents of this `EventManagementSystem` folder to its root. Do not commit `.venv/` or `__pycache__/`.
2. In Vercel, choose **Add New → Project**, import that GitHub repository, and set **Root Directory** to `EventManagementSystem` only if that folder is nested inside a larger repository; otherwise keep the repository root.
3. Keep the detected Python/Flask framework setting. Do not set a custom build command or output directory. Select **Deploy**.
4. Verify the deployment URL at `/`, `/events`, `/booking`, `/my-bookings`, `/css/style.css`, and `/js/script.js`. Test event search and booking flows from the site.

### Deploy through Vercel CLI

From the project root, install/sign in to the Vercel CLI if needed, then run `vercel` and follow the prompts to link/create the project. This creates a preview deployment. After verifying it, run `vercel --prod` to deploy to production.

Vercel deployment is not performed or verified merely by adding this configuration; the actual build and live URL must be checked in your Vercel account.

### Vercel limitation: in-memory data

This project intentionally uses no database or file persistence. Vercel functions may start fresh instances, restart, or handle separate requests on different instances. As a result, bookings, cancellations, booking IDs, and changed seat counts are not durable and may disappear or differ between requests. This is acceptable for a demo, but reliable bookings require a persistent data store; do not treat this in-memory implementation as production booking inventory.

## API

- `GET /api/events` — all events; optional `q` and `category` query parameters.
- `GET /api/events/<id>` — one event.
- `GET /api/events/search?q=<text>&category=<category>` — search and filter.
- `POST /api/bookings` — create a booking; JSON fields: `event_id`, `name`, `email`, `phone`, and integer `tickets` (1–10).
- `GET /api/bookings` — all bookings, including cancelled ones.
- `DELETE /api/bookings/<id>` — cancel a confirmed booking and restore its seats.

This is a demo application, not a production booking/payment system. Payments are simulated, and in-memory bookings are shared by all browser users while the process runs. External event images and fonts need an internet connection; the layout remains usable without them.
