# fuzzy-lab

A web-based Decision Support System (DSS) for recommending crispy chicken stalls using the **Fuzzy Tsukamoto** method. The application evaluates stalls based on price, cleanliness, and distance to generate recommendation scores and categories.

## Key Features

- **Dashboard:** Displays stall statistics, recommendation rankings, and calculation history.
- **Fuzzy Lab:** Interactive fuzzy calculation simulator with membership values, inference rules, and defuzzification results.
- **Data Management:** Add, edit, delete, and manage crispy chicken stall data.
- **Recommendation System:** Ranks stalls based on their fuzzy scores.
- **Calculation History:** Stores previous fuzzy calculation results.
- **Location Integration:** Location-related API configuration for geocoding and place search.

## Tech Stack & Tools

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Django 5.0+ |
| Frontend | HTML, CSS, JavaScript |
| CSS Framework | Tailwind CSS |
| Database | Firebase Cloud Firestore, SQLite |
| Local Data Storage | JSON (Firestore fallback) |
| API Integration | Geoapify API configuration |
| Data Visualization | Chart.js |
| Interactive Maps | Leaflet.js |
| Icons | Font Awesome, Material Symbols |
| Python Libraries | Firebase Admin SDK, OpenPyXL |
| Version Control | Git, GitHub |
| Code Editor | Visual Studio Code |


## ⚙️ Installation & Setup

**1. Clone the repository**

```bash
git clone https://github.com/arynipuspita25/fuzzy-lab.git
cd fuzzy-lab
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate the environment:

```bash
# Windows
venv\Scripts\activate

# Linux / macOS / Git Bash
source venv/Scripts/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure Firebase (Optional)**

Place your Firebase service account credentials in the project root as:

```text
firebase_credentials.json
```

Alternatively, configure the `FIREBASE_CREDENTIALS` environment variable with the credentials file path.

If Firebase is unavailable or credentials are not configured, the application uses local JSON storage as a fallback.

**5. Configure Geoapify API (Optional)**

Set your API key as an environment variable:

```bash
GEOAPIFY_API_KEY=your_api_key
```

**6. Run database migrations**

```bash
python manage.py migrate
```

**7. Run the development server**

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```
