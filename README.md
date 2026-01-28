# ShavtsApp - Military Duty Roster Scheduler

A web application for scheduling military duty rosters with automatic optimization.

## Features

- **Mission Management**: Define missions with duration, personnel requirements, and constraints
- **Soldier Management**: Organize soldiers by unit (mahzor) and type (regular, commander, driver, radio operator)
- **Unavailability Tracking**: Specify when soldiers cannot work
- **Auto-Complete Algorithm**: Automatically generates optimal schedules considering:
  - Rest time requirements
  - Same-unit constraints
  - Fair distribution of workload
  - Personnel type matching
- **Interactive Timetable**: View and edit generated schedules
- **Statistics Dashboard**: Track workload distribution and fairness metrics

## Technology Stack

- **Backend**: Flask + SQLAlchemy (Python)
- **Frontend**: React + TypeScript + Vite
- **Database**: SQLite
- **Styling**: Tailwind CSS

## Project Structure

```
shavtsapp/
├── backend/
│   ├── api/              # REST API endpoints
│   ├── core/             # Scheduling algorithms
│   ├── models/           # Database models
│   ├── services/         # Business logic
│   ├── app.py            # Flask app factory
│   └── config.py         # Configuration
├── frontend/
│   ├── src/
│   │   ├── api/          # API client
│   │   ├── components/   # React components
│   │   └── pages/        # Page components
│   └── ...
├── data/                 # SQLite database
├── archive/              # Old code for reference
├── run.py                # Entry point
└── requirements.txt      # Python dependencies
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+

### Backend Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the backend:
   ```bash
   python run.py
   ```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start development server:
   ```bash
   npm run dev
   ```

The app will be available at `http://localhost:3000`

## API Endpoints

### Missions
- `GET /api/missions` - List all missions
- `POST /api/missions` - Create a mission
- `PUT /api/missions/:id` - Update a mission
- `DELETE /api/missions/:id` - Delete a mission

### Mahzorim (Units)
- `GET /api/mahzorim` - List all units with soldiers
- `POST /api/mahzorim` - Create a unit
- `POST /api/mahzorim/:id/soldiers` - Add soldier to unit

### Soldiers
- `GET /api/soldiers` - List all soldiers
- `PUT /api/soldiers/:id` - Update a soldier
- `DELETE /api/soldiers/:id` - Delete a soldier

### Unavailabilities
- `GET /api/unavailabilities` - List unavailabilities
- `POST /api/unavailabilities` - Create unavailability
- `DELETE /api/unavailabilities/:id` - Delete unavailability

### Schedule
- `GET /api/schedules` - List all schedules
- `POST /api/schedule/generate` - Generate new schedule
- `GET /api/schedule/:id` - Get schedule details
- `GET /api/schedule/:id/timetable` - Get timetable format

### Statistics
- `GET /api/stats` - Get overall statistics

## Core Algorithm

The scheduling algorithm (`backend/core/auto_complete.py`) works as follows:

1. **Mission Expansion**: Converts mission definitions into individual time slots
2. **Soldier Combination**: Creates all possible mission-soldier combinations
3. **Constraint Filtering**: Removes invalid combinations based on unavailabilities
4. **Optimal Selection**: For each time slot:
   - Selects mahzor with lowest average workload
   - Picks soldier with fewest assignments
   - Considers mission variety per soldier
5. **Rest Tracking**: Maintains rest requirements between missions

## License

MIT License
