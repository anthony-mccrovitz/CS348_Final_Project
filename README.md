# Fitness & Workout Tracker - CS348 Project

A database-backed web application for tracking workouts, exercises, and fitness progress.

## 🎯 Project Overview

This application allows users to:
- Log workout sessions with multiple exercises
- Track sets, reps, and weights for each exercise
- View detailed statistics and reports
- Filter workouts by date range, muscle group, or exercise type
- Monitor progress over time

## 📊 Database Design

### Tables and Relationships

#### **Users**
- `id` (INTEGER, PRIMARY KEY)
- `name` (VARCHAR(100), NOT NULL)
- `email` (VARCHAR(100), NOT NULL, UNIQUE)
- `weight` (FLOAT)
- `created_at` (DATETIME)

#### **MuscleGroups**
- `id` (INTEGER, PRIMARY KEY)
- `name` (VARCHAR(50), NOT NULL, UNIQUE)
- `description` (TEXT)

#### **ExerciseTypes**
- `id` (INTEGER, PRIMARY KEY)
- `name` (VARCHAR(100), NOT NULL, UNIQUE)
- `muscle_group_id` (INTEGER, FOREIGN KEY → MuscleGroups.id)
- `description` (TEXT)
- `is_bodyweight` (BOOLEAN)

#### **Workouts**
- `id` (INTEGER, PRIMARY KEY)
- `user_id` (INTEGER, FOREIGN KEY → Users.id)
- `date` (DATE, NOT NULL)
- `duration_minutes` (INTEGER)
- `notes` (TEXT)
- `created_at` (DATETIME)

#### **WorkoutExercises** (Junction Table)
- `id` (INTEGER, PRIMARY KEY)
- `workout_id` (INTEGER, FOREIGN KEY → Workouts.id)
- `exercise_type_id` (INTEGER, FOREIGN KEY → ExerciseTypes.id)
- `sets` (INTEGER, NOT NULL)
- `reps` (INTEGER, NOT NULL)
- `weight` (FLOAT)
- `notes` (VARCHAR(200))

### Relationships
- Users → Workouts (One-to-Many)
- MuscleGroups → ExerciseTypes (One-to-Many)
- Workouts → WorkoutExercises (One-to-Many)
- ExerciseTypes → WorkoutExercises (One-to-Many)

## ✅ Stage 2 Requirements

### Requirement 1: Workout CRUD Operations
**Location:** React `/workouts` route + API endpoints

Users can:
- ✅ **Create** new workouts with multiple exercises
- ✅ **Read/View** all workouts with exercise details
- ✅ **Update** existing workouts (edit exercises, sets, reps, weights)
- ✅ **Delete** workouts

**Supporting Tables:** WorkoutExercises table is automatically managed when creating/updating workouts.

**Dynamic UI Components:**
- Exercise dropdown list populated from `ExerciseTypes` table via `/api/exercise-types`
- Shows muscle group for each exercise from database

**API Endpoints:**
- `GET /api/workouts` - List all workouts
- `GET /api/workouts/<id>` - Get specific workout
- `POST /api/workouts` - Create workout
- `PUT /api/workouts/<id>` - Update workout
- `DELETE /api/workouts/<id>` - Delete workout

### Requirement 2: Workout Reports with Filtering
**Location:** React `/reports` route + `/api/reports/workouts`

Features:
- ✅ **Filter by Date Range** (start date to end date)
- ✅ **Filter by Muscle Group** (dropdown populated from database)
- ✅ **Filter by Exercise Type** (dropdown populated from database)
- ✅ **Statistics Calculated:**
  - Total workouts in date range
  - Average workout duration
  - Total volume lifted (sets × reps × weight)
  - Average volume per workout
  - Total exercises performed
  - Average exercises per workout
  - Top 5 most-performed exercises
  - Muscle group distribution chart

**Dynamic UI Components:**
- Muscle Groups dropdown: Built from `MuscleGroups` table via `/api/muscle-groups`
- Exercise Types dropdown: Built from `ExerciseTypes` table via `/api/exercise-types`
- Both dropdowns dynamically query the database on component mount

## 🚀 Getting Started

### Prerequisites
- Python 3.7+
- Node.js 14+ and npm
- Flask
- SQLAlchemy

### Installation

1. **Backend Setup:**
```bash
cd Stage_1
pip install Flask flask-cors flask-sqlalchemy
```

2. **Frontend Setup:**
```bash
cd frontend
npm install
```

### Running the Application

1. **Start the Flask backend** (Terminal 1):
```bash
cd Stage_1
python3 app.py
```

The server will start at `http://127.0.0.1:5000`

2. **Start the React frontend** (Terminal 2):
```bash
cd Stage_1/frontend
npm start
```

The React app will open at `http://localhost:3000`

### Sample Data

The application automatically initializes with:
- 7 muscle groups (Chest, Back, Legs, Shoulders, Arms, Core, Cardio)
- 25+ exercise types across all muscle groups
- 1 sample user (Anthony McCrovitz)
- 4 sample workouts with various exercises

## 🎥 Demo Points for Stage 2

### Point (a): Insert, Update, Delete Data
**Workout Management (`/workouts` route):**
1. Click "Add Workout" to create a new workout
2. Select date, add exercises from dropdown (populated from database)
3. Enter sets, reps, and weight for each exercise
4. Click "Edit" to modify an existing workout
5. Click "Delete" to remove a workout

### Point (b): Filter Data and Display Report
**Reports (`/reports` route):**
1. Select date range (defaults to last 30 days)
2. Optionally filter by Muscle Group (dropdown from DB)
3. Optionally filter by Exercise Type (dropdown from DB)
4. Click "Generate Report" to see:
   - Comprehensive statistics
   - Top exercises ranking
   - Muscle group distribution chart
   - Filtered workout list
5. Modify filters and regenerate to show data changes

### Point (c): Dynamic UI Components from Database
**Demonstrated in both pages:**

**Workouts Page:**
- Exercise dropdown: Queries `/api/exercise-types` endpoint
- Shows 25+ exercises with muscle groups
- Code location: `frontend/src/components/WorkoutModal.js` (loadExerciseTypes function)

**Reports Page:**
- Muscle Groups dropdown: Queries `/api/muscle-groups` endpoint
- Exercise Types dropdown: Queries `/api/exercise-types` endpoint
- Both populated on component mount
- Code location: `frontend/src/components/Reports.js` (loadMuscleGroups, loadExerciseTypes)

## 📁 Project Structure

```
Stage_1/
├── app.py                      # Flask backend with all API endpoints
├── app.db                      # SQLite database
├── requirements_project.txt    # Python dependencies
├── README.md                   # This file
├── DEMO_GUIDE.md              # Stage 2 demo guide
└── frontend/                   # React frontend
    ├── package.json
    ├── public/
    │   └── index.html
    └── src/
        ├── index.js
        ├── index.css
        ├── App.js
        ├── App.css
        └── components/
            ├── Navigation.js
            ├── Navigation.css
            ├── Home.js
            ├── Home.css
            ├── Workouts.js
            ├── Workouts.css
            ├── WorkoutModal.js
            ├── WorkoutModal.css
            ├── Reports.js
            └── Reports.css
```

## 🛠 Technology Stack

- **Backend:** Python, Flask, SQLAlchemy
- **Database:** SQLite
- **Frontend:** React 18, React Router v6
- **API:** RESTful JSON API with proxy configuration

## 📝 API Documentation

### Endpoints

**Helper Endpoints (Dynamic UI):**
- `GET /api/users` - Get all users
- `GET /api/muscle-groups` - Get all muscle groups
- `GET /api/exercise-types` - Get all exercise types

**Workout CRUD (Requirement 1):**
- `GET /api/workouts` - Get all workouts
- `GET /api/workouts/<id>` - Get specific workout
- `POST /api/workouts` - Create new workout
- `PUT /api/workouts/<id>` - Update workout
- `DELETE /api/workouts/<id>` - Delete workout

**Reports (Requirement 2):**
- `GET /api/reports/workouts?start_date=&end_date=&muscle_group_id=&exercise_type_id=` - Generate filtered report

## 🔄 Development Workflow

1. Backend runs on port 5000
2. React dev server runs on port 3000
3. React proxies API calls to backend (configured in package.json)
4. Hot reload enabled for both frontend and backend

## 📝 Future Enhancements (Stage 3)

- SQL Injection protection (prepared statements - already using SQLAlchemy ORM)
- Database indexes for query optimization
- Transactions and isolation levels
- Progress tracking charts with data visualization
- Exercise performance history graphs
- Personal records (PRs) tracking
- Cloud deployment (Google Cloud Platform)

## 👨‍💻 Author

Anthony McCrovitz  
CS348 - Fall 2025  
Purdue University
