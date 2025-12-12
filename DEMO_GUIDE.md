# Stage 2 Demo Guide - Fitness & Workout Tracker

## 🎬 Demo Recording Checklist (5-15 minutes)

### Part 1: Introduction (1 minute)
- [ ] Introduce yourself and the project
- [ ] Explain the application: "Fitness & Workout Tracker - helps users log workouts and track progress"
- [ ] Show the database design document briefly

### Part 2: Database Design (2 minutes)
- [ ] Open `DATABASE_DESIGN.md` or show a diagram
- [ ] Explain the 5 tables:
  - **Users** - stores user information
  - **MuscleGroups** - categories for exercises (Chest, Back, Legs, etc.)
  - **ExerciseTypes** - catalog of exercises with foreign key to MuscleGroups
  - **Workouts** - workout sessions with foreign key to Users
  - **WorkoutExercises** - junction table linking workouts to exercises with performance data
- [ ] Mention primary keys and foreign keys
- [ ] Explain relationships (One-to-Many, cascading deletes)

### Part 3: Requirement 1 - Workout CRUD (5 minutes)

#### Demo Points:
1. **Show existing workouts:**
   - Open `workouts.html`
   - Show the list of sample workouts
   - Point out the data coming from the database

2. **INSERT (Create):**
   - Click "Add Workout" button
   - **IMPORTANT:** Show that the exercise dropdown is populated from the database
   - Select a date (today or tomorrow)
   - Add multiple exercises:
     - Example 1: Bench Press - 4 sets, 10 reps, 185 lbs
     - Example 2: Incline Dumbbell Press - 3 sets, 12 reps, 65 lbs
     - Example 3: Push-ups - 3 sets, 20 reps, 0 lbs (bodyweight)
   - Add duration (e.g., 60 minutes)
   - Add notes: "Great chest day, felt strong!"
   - Click "Save Workout"
   - **Show** the new workout appears in the list

3. **UPDATE (Edit):**
   - Click "Edit" on the workout you just created
   - Change some values (e.g., increase weight to 190 lbs on bench press)
   - Add another exercise
   - Click "Save Workout"
   - **Show** the changes are reflected

4. **DELETE:**
   - Click "Delete" on a workout
   - Confirm the deletion
   - **Show** the workout is removed from the list

#### Code Walkthrough (2 minutes):
- Open `app.py` in your editor
- Show the CRUD endpoints:
  - `POST /api/workouts` (lines ~161-202) - Creates workout and exercises
  - `PUT /api/workouts/<id>` (lines ~204-243) - Updates workout
  - `DELETE /api/workouts/<id>` (lines ~245-250) - Deletes workout
- Explain how exercises are managed in the supporting `WorkoutExercises` table
- Show the SQLAlchemy ORM code (no raw SQL - safer!)

### Part 4: Requirement 2 - Reports with Filtering (5 minutes)

#### Demo Points:
1. **Show Dynamic Dropdowns:**
   - Open `reports.html`
   - **CRITICAL:** Point out the note "Dropdown lists are populated dynamically from the database"
   - Open browser DevTools (F12) > Network tab
   - Refresh the page
   - **Show** the API calls:
     - `/api/muscle-groups` - populating muscle group dropdown
     - `/api/exercise-types` - populating exercise type dropdown
   - Show the dropdowns are filled with database data

2. **Generate Initial Report:**
   - Set date range (e.g., last 30 days - should be pre-filled)
   - Leave filters as "All"
   - Click "Generate Report"
   - **Show** the statistics section:
     - Total workouts
     - Average duration
     - Total volume lifted
     - Average volume per workout
     - Top exercises
     - Muscle group distribution chart

3. **Filter by Muscle Group:**
   - Select "Chest" from muscle group dropdown
   - Click "Generate Report"
   - **Show** that statistics update
   - **Show** only chest exercises appear in the workout list
   - Note the change in total volume, top exercises, etc.

4. **Filter by Exercise Type:**
   - Reset filters
   - Select specific exercise (e.g., "Bench Press")
   - Click "Generate Report"
   - **Show** only workouts containing bench press
   - Note the focused statistics

5. **Filter by Date Range:**
   - Set date range to last 7 days
   - Click "Generate Report"
   - **Show** fewer workouts
   - **Show** how statistics change based on filtered data

6. **Add Data and Regenerate:**
   - Go back to Workouts page
   - Add a new workout with different exercises (e.g., leg day)
   - Return to Reports page
   - Click "Generate Report"
   - **Show** new data appears in statistics
   - **Show** top exercises updated
   - **Show** muscle group distribution changed

#### Code Walkthrough (2 minutes):
- Open `app.py`
- Show `/api/reports/workouts` endpoint (lines ~252-360)
- Explain filtering logic:
  - Date range filtering
  - Muscle group filtering
  - Exercise type filtering
- Show statistics calculations:
  - Total volume = sum(sets × reps × weight)
  - Averages
  - Top exercises ranking
  - Muscle group distribution
- Open `reports.html` in editor
- Show dynamic dropdown code (lines ~148-180):
  - `loadMuscleGroups()` - fetches from `/api/muscle-groups`
  - `loadExerciseTypes()` - fetches from `/api/exercise-types`

### Part 5: Dynamic UI Components from Database (2 minutes)

**This is a critical requirement - emphasize it!**

#### Muscle Groups Dropdown:
1. Open `reports.html` in browser DevTools > Network
2. Refresh page
3. Show `/api/muscle-groups` request and response
4. Open `app.py` and show endpoint (lines ~75-83)
5. Explain: "This dropdown is NOT hardcoded - it queries the database"
6. Show the code that populates it in `reports.html` (lines ~148-161)

#### Exercise Types Dropdown:
1. Show `/api/exercise-types` request and response in DevTools
2. Open `app.py` and show endpoint (lines ~85-103)
3. Show it returns 25+ exercises from the database
4. Show the code in both `workouts.html` and `reports.html` that uses this
5. Explain: "If I add a new exercise to the database, it automatically appears in the dropdowns"

#### Demonstration (Optional but impressive):
- Open a SQLite browser or Python shell
- Add a new exercise to the database directly
- Refresh the page
- Show the new exercise appears in the dropdown

### Part 6: Wrap-up (1 minute)
- Summarize what was demonstrated:
  - ✅ Database with proper relationships (5 tables, PKs, FKs)
  - ✅ CRUD operations on Workouts with supporting WorkoutExercises table
  - ✅ Report with multiple filters and comprehensive statistics
  - ✅ Dynamic UI components populated from database
- Mention future enhancements for Stage 3:
  - SQL injection protection
  - Database indexes
  - Transactions and concurrency
  - Cloud deployment

## 🚀 Quick Start Commands

### Start the application:
```bash
cd "Stage_1"
python app.py
```

### Open frontend:
1. Open `Frontend/index.html` in browser
2. Or serve via HTTP server:
```bash
cd Frontend
python3 -m http.server 8000
# Then visit http://localhost:8000
```

### Test API endpoints (optional):
```bash
# Get all muscle groups
curl http://127.0.0.1:5000/api/muscle-groups

# Get all exercise types
curl http://127.0.0.1:5000/api/exercise-types

# Get all workouts
curl http://127.0.0.1:5000/api/workouts

# Get report
curl "http://127.0.0.1:5000/api/reports/workouts?user_id=1&start_date=2024-10-01&end_date=2024-11-30"
```

## 📝 Important Notes for Recording

1. **Clear Audio:** Use a good microphone
2. **Screen Resolution:** Use 1920×1080 or 1280×720
3. **Font Size:** Increase terminal and editor font sizes
4. **Slow Down:** Speak clearly and don't rush
5. **Show Code:** Zoom into relevant code sections
6. **Highlight:** Use your cursor or annotation tools to highlight important parts
7. **Test First:** Do a complete run-through before recording
8. **Browser DevTools:** Have it open to show API calls
9. **Confidence:** You built something cool - be proud!

## 🎯 Key Points to Emphasize

1. **Database Design:**
   - Proper normalization
   - Foreign key relationships
   - Cascade deletes for data integrity

2. **Requirement 1 (CRUD):**
   - NOT just one table - Workouts + WorkoutExercises
   - Creating a workout automatically creates multiple WorkoutExercise records
   - Deleting a workout cascades to delete exercises

3. **Requirement 2 (Reports):**
   - Multiple filter options working together
   - Real-time statistics calculation
   - Complex queries joining multiple tables

4. **Dynamic UI:**
   - Dropdowns pull from database, NOT hardcoded
   - Show the API calls in DevTools
   - Show the code that makes the API calls

## 🐛 Troubleshooting

### If app.py won't start:
```bash
# Install dependencies
pip install Flask flask-cors flask-sqlalchemy

# Delete old database
rm app.db

# Run again
python app.py
```

### If frontend shows errors:
- Check that Flask is running on port 5000
- Check browser console for CORS errors
- Make sure you're opening the HTML files via HTTP (not file://)

### If database has old data:
```bash
rm app.db
python app.py
# This will recreate database with fresh sample data
```

## 📹 Recording Tools

Recommended software:
- **macOS:** QuickTime Player (Cmd+Shift+5) or OBS Studio
- **Windows:** OBS Studio or Windows Game Bar
- **Linux:** OBS Studio or SimpleScreenRecorder

## ✅ Final Checklist Before Recording

- [ ] Flask server running without errors
- [ ] Frontend opens correctly
- [ ] Can create, edit, delete workouts
- [ ] Reports page loads
- [ ] Filters work correctly
- [ ] Browser DevTools ready to show API calls
- [ ] Code editor open with app.py and HTML files
- [ ] DATABASE_DESIGN.md ready to show
- [ ] Screen recording software tested
- [ ] Audio tested
- [ ] Script/outline ready

Good luck with your demo! 🎉

