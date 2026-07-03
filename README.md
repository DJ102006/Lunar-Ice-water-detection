# Lunar Ice Finder MVP

This project is the first working prototype for a lunar water-ice candidate detector.

The MVP flow is:

```text
React uploads a Moon image
        -> Django REST receives it
        -> OpenCV marks dark crater/shadow candidates
        -> API returns the annotated image and confidence data
```

This first version is a visual estimator. It does not confirm real water ice yet. Later versions can add lunar coordinate matching, NASA/ISRO data layers, and a trained segmentation model.

## Project Structure

```text
backend/
  analysis/
    services/image_processor.py
    views.py
  lunar_backend/
    settings.py
    urls.py
  manage.py
  requirements.txt

frontend/
  src/
    App.jsx
    main.jsx
    styles.css
  package.json
  vite.config.js
```

## Backend Setup

From the project root:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The backend runs at:

```text
http://localhost:8000
```

Main API:

```text
POST http://localhost:8000/api/analyze/
```

Form fields:

```text
image: uploaded Moon image
region: north | south | unknown
```

## Frontend Setup

Open a second terminal from the project root:

```bash
cd frontend
npm.cmd install
npm.cmd run dev
```

The frontend runs at:

```text
http://localhost:5173
```

PowerShell may block `npm` directly on some Windows machines. Use `npm.cmd` if that happens.

## Next Backend Upgrades

1. Add heatmap output instead of only circles.
2. Store each analysis request in the database.
3. Add lunar coordinate inputs.
4. Add real datasets: temperature, elevation, shadow masks, radar, spectral indicators.
5. Replace heuristic scoring with a PyTorch segmentation model.
