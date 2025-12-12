# Quick Start Guide - Fitness Tracker

## 🚀 Get Running in 2 Minutes

### Step 1: Install Backend Dependencies
```bash
cd Stage_1
pip install Flask flask-cors flask-sqlalchemy
```

### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
```

### Step 3: Start Backend (Terminal 1)
```bash
cd Stage_1
python3 app.py
```

You should see:
```
Creating muscle groups...
Creating exercise types...
Creating sample user...
Creating sample workouts...
✓ Database initialized with sample data!
  - 7 muscle groups
  - 25 exercise types
  - 1 user (Anthony McCrovitz)
  - 4 sample workouts
 * Running on http://127.0.0.1:5000
```

### Step 4: Start Frontend (Terminal 2)
```bash
cd Stage_1/frontend
npm start
```

Browser should automatically open to `http://localhost:3000`

## ✅ Verify It's Working

1. **Home Page** - Should show quick stats
2. **My Workouts** - Should show 4 sample workouts
3. **Reports** - Click "Generate Report" to see statistics

## 🎯 Stage 2 Demo Checklist

### Requirement 1: CRUD Operations
- [ ] Click "Add Workout" button
- [ ] Notice exercise dropdown is populated from database
- [ ] Create a workout with 2-3 exercises
- [ ] Edit the workout you just created
- [ ] Delete a workout

### Requirement 2: Reports & Filtering
- [ ] Go to Reports page
- [ ] Notice dropdowns are populated from database
- [ ] Generate report with default filters
- [ ] Filter by specific muscle group (e.g., "Chest")
- [ ] Filter by specific exercise
- [ ] Show statistics update dynamically

### Requirement 3: Dynamic UI
- [ ] Open browser DevTools (F12) > Network tab
- [ ] Refresh Reports page
- [ ] Show API calls to `/api/muscle-groups` and `/api/exercise-types`
- [ ] Show dropdown options match database content

## 🐛 Troubleshooting

### Port 5000 already in use
```bash
# Find and kill the process
lsof -ti:5000 | xargs kill -9
# Or use a different port in app.py
```

### Port 3000 already in use
The React app will prompt you to use a different port (Y to continue)

### Database issues
```bash
rm app.db
python3 app.py
# This recreates the database with fresh data
```

### npm install fails
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## 📸 Screenshot Ideas for Demo

1. Database schema (show tables and relationships)
2. Workouts page with CRUD operations
3. Create/Edit modal with dropdown from database
4. Reports page with filters
5. Statistics display
6. Browser DevTools showing API calls
7. Code snippets from app.py (API endpoints)
8. Code snippets from React components (dynamic dropdowns)

## 🎥 Recording Tips

- Use 1920×1080 or 1280×720 resolution
- Zoom in on code (Cmd++ or Ctrl++)
- Speak slowly and clearly
- Show, don't just tell
- Test everything before recording
- Have a backup plan if something fails

## 📝 Key Points to Mention

1. **Stack**: Python + Flask + SQLAlchemy + React
2. **Database**: 5 tables with proper relationships
3. **Req 1**: Full CRUD on Workouts + WorkoutExercises
4. **Req 2**: Complex filtering with 6+ statistics
5. **Dynamic UI**: 2+ dropdowns populated from database
6. **Code Quality**: Using ORM (no raw SQL = safer)

Good luck! 🍀

