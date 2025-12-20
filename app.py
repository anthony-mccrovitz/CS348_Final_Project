from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, timedelta
import os

app = Flask(__name__)
CORS(app)

db_url = os.environ.get("DATABASE_URL")
# Render/Vercel provide postgres://; SQLAlchemy expects postgresql://
if db_url and db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
db_path = os.path.join(os.path.dirname(__file__), 'app.db')
app.config['SQLALCHEMY_DATABASE_URI'] = db_url or f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== DATABASE MODELS ====================

@app.route("/", methods=["GET"])
def health():
    """Simple health check for deployment"""
    return jsonify({"status": "ok", "message": "API is running"}), 200


class User(db.Model):
    """Users who track their workouts"""
    __tablename__ = 'users'
    __table_args__ = (
        db.Index('ix_users_email', 'email'),
    )
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    weight = db.Column(db.Float)  # Current weight in lbs/kg
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    workouts = db.relationship('Workout', backref='user', lazy=True, cascade='all, delete-orphan')

class MuscleGroup(db.Model):
    """Muscle groups for categorizing exercises"""
    __tablename__ = 'muscle_groups'
    __table_args__ = (
        db.Index('ix_muscle_groups_name', 'name'),
    )
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.Text)
    
    exercises = db.relationship('ExerciseType', backref='muscle_group', lazy=True)

class ExerciseType(db.Model):
    """Catalog of exercise types"""
    __tablename__ = 'exercise_types'
    __table_args__ = (
        db.Index('ix_exercise_types_muscle_group', 'muscle_group_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    muscle_group_id = db.Column(db.Integer, db.ForeignKey('muscle_groups.id'), nullable=False)
    description = db.Column(db.Text)
    is_bodyweight = db.Column(db.Boolean, default=False)
    
    workout_exercises = db.relationship('WorkoutExercise', backref='exercise_type', lazy=True)

class Workout(db.Model):
    """Individual workout sessions"""
    __tablename__ = 'workouts'
    __table_args__ = (
        db.Index('ix_workouts_user_date', 'user_id', 'date'),
    )
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer)  # Total workout duration
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    exercises = db.relationship('WorkoutExercise', backref='workout', lazy=True, cascade='all, delete-orphan')

class WorkoutExercise(db.Model):
    """Exercises performed in a workout with sets/reps/weight"""
    __tablename__ = 'workout_exercises'
    __table_args__ = (
        db.Index('ix_workout_exercises_workout', 'workout_id'),
        db.Index('ix_workout_exercises_exercise_type', 'exercise_type_id'),
    )
    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_type_id = db.Column(db.Integer, db.ForeignKey('exercise_types.id'), nullable=False)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    weight = db.Column(db.Float, default=0.0)  # Weight in lbs/kg
    notes = db.Column(db.String(200))

# ==================== API ROUTES ====================

# Helper endpoints for dynamic UI components

def parse_date(value):
    try:
        return datetime.fromisoformat(value).date()
    except Exception:
        return None


def parse_int(value):
    try:
        return int(value)
    except Exception:
        return None


def parse_float(value):
    try:
        return float(value)
    except Exception:
        return None


def create_sample_data():
    """Seed the database with sample data (idempotent helper)."""
    # Create muscle groups
    muscle_groups = [
        MuscleGroup(name='Chest', description='Chest muscles - pectorals'),
        MuscleGroup(name='Back', description='Back muscles - lats, traps, rhomboids'),
        MuscleGroup(name='Legs', description='Leg muscles - quads, hamstrings, glutes, calves'),
        MuscleGroup(name='Shoulders', description='Shoulder muscles - deltoids'),
        MuscleGroup(name='Arms', description='Arm muscles - biceps, triceps, forearms'),
        MuscleGroup(name='Core', description='Core muscles - abs, obliques'),
        MuscleGroup(name='Cardio', description='Cardiovascular exercises')
    ]
    db.session.add_all(muscle_groups)
    db.session.flush()

    # Create exercise types
    exercises = [
        # Chest
        ExerciseType(name='Bench Press', muscle_group_id=muscle_groups[0].id, description='Barbell bench press'),
        ExerciseType(name='Incline Dumbbell Press', muscle_group_id=muscle_groups[0].id, description='Incline press with dumbbells'),
        ExerciseType(name='Push-ups', muscle_group_id=muscle_groups[0].id, description='Bodyweight push-ups', is_bodyweight=True),
        ExerciseType(name='Cable Flyes', muscle_group_id=muscle_groups[0].id, description='Cable chest flyes'),
        # Back
        ExerciseType(name='Deadlift', muscle_group_id=muscle_groups[1].id, description='Barbell deadlift'),
        ExerciseType(name='Pull-ups', muscle_group_id=muscle_groups[1].id, description='Pull-ups', is_bodyweight=True),
        ExerciseType(name='Barbell Rows', muscle_group_id=muscle_groups[1].id, description='Bent-over barbell rows'),
        ExerciseType(name='Lat Pulldown', muscle_group_id=muscle_groups[1].id, description='Lat pulldown machine'),
        # Legs
        ExerciseType(name='Squat', muscle_group_id=muscle_groups[2].id, description='Barbell back squat'),
        ExerciseType(name='Romanian Deadlift', muscle_group_id=muscle_groups[2].id, description='RDL for hamstrings'),
        ExerciseType(name='Leg Press', muscle_group_id=muscle_groups[2].id, description='Leg press machine'),
        ExerciseType(name='Lunges', muscle_group_id=muscle_groups[2].id, description='Walking or stationary lunges'),
        ExerciseType(name='Calf Raises', muscle_group_id=muscle_groups[2].id, description='Standing calf raises'),
        # Shoulders
        ExerciseType(name='Overhead Press', muscle_group_id=muscle_groups[3].id, description='Standing barbell press'),
        ExerciseType(name='Lateral Raises', muscle_group_id=muscle_groups[3].id, description='Dumbbell lateral raises'),
        ExerciseType(name='Face Pulls', muscle_group_id=muscle_groups[3].id, description='Cable face pulls'),
        # Arms
        ExerciseType(name='Barbell Curl', muscle_group_id=muscle_groups[4].id, description='Standing barbell curl'),
        ExerciseType(name='Tricep Dips', muscle_group_id=muscle_groups[4].id, description='Bodyweight or weighted dips', is_bodyweight=True),
        ExerciseType(name='Hammer Curls', muscle_group_id=muscle_groups[4].id, description='Dumbbell hammer curls'),
        ExerciseType(name='Skull Crushers', muscle_group_id=muscle_groups[4].id, description='Lying tricep extensions'),
        # Core
        ExerciseType(name='Plank', muscle_group_id=muscle_groups[5].id, description='Plank hold', is_bodyweight=True),
        ExerciseType(name='Hanging Leg Raises', muscle_group_id=muscle_groups[5].id, description='Hanging leg raises', is_bodyweight=True),
        ExerciseType(name='Russian Twists', muscle_group_id=muscle_groups[5].id, description='Weighted russian twists'),
        # Cardio
        ExerciseType(name='Running', muscle_group_id=muscle_groups[6].id, description='Treadmill or outdoor running', is_bodyweight=True),
        ExerciseType(name='Cycling', muscle_group_id=muscle_groups[6].id, description='Stationary bike or outdoor cycling', is_bodyweight=True),
    ]
    db.session.add_all(exercises)
    db.session.flush()

    # Create a sample user
    user = User(name='Anthony McCrovitz', email='anthony@example.com', weight=180.0)
    db.session.add(user)
    db.session.flush()

    today = date.today()

    # Workout 1 - Push day (7 days ago)
    workout1 = Workout(user_id=user.id, date=today - timedelta(days=7), duration_minutes=75, notes='Great push day, felt strong!')
    db.session.add(workout1)
    db.session.flush()
    db.session.add_all([
        WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[0].id, sets=4, reps=8, weight=185),
        WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[1].id, sets=3, reps=10, weight=65),
        WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[13].id, sets=4, reps=8, weight=95),
        WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[17].id, sets=3, reps=12, weight=0),
    ])

    # Workout 2 - Pull day (5 days ago)
    workout2 = Workout(user_id=user.id, date=today - timedelta(days=5), duration_minutes=80, notes='Back day - focused on form')
    db.session.add(workout2)
    db.session.flush()
    db.session.add_all([
        WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[4].id, sets=4, reps=5, weight=275),
        WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[5].id, sets=4, reps=8, weight=0),
        WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[6].id, sets=4, reps=10, weight=135),
        WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[16].id, sets=3, reps=12, weight=50),
    ])

    # Workout 3 - Leg day (3 days ago)
    workout3 = Workout(user_id=user.id, date=today - timedelta(days=3), duration_minutes=90, notes='Leg day - tough but good')
    db.session.add(workout3)
    db.session.flush()
    db.session.add_all([
        WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[8].id, sets=5, reps=5, weight=225),
        WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[9].id, sets=4, reps=8, weight=185),
        WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[10].id, sets=3, reps=12, weight=400),
        WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[12].id, sets=3, reps=15, weight=90),
    ])

    # Workout 4 - Upper body (1 day ago)
    workout4 = Workout(user_id=user.id, date=today - timedelta(days=1), duration_minutes=70, notes='Upper body hypertrophy work')
    db.session.add(workout4)
    db.session.flush()
    db.session.add_all([
        WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[0].id, sets=3, reps=12, weight=165),
        WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[7].id, sets=3, reps=10, weight=140),
        WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[14].id, sets=3, reps=15, weight=25),
        WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[18].id, sets=3, reps=12, weight=35),
    ])

    db.session.commit()
    print("✓ Seeded sample data: 7 muscle groups, 25+ exercises, 1 user, 4 workouts")


def seed_if_needed():
    """Ensure tables exist and seed sample data if empty."""
    with app.app_context():
        db.create_all()
        if User.query.count() == 0:
            create_sample_data()


@app.route("/api/users", methods=['GET'])
def get_users():
    """Get all users for dropdown lists"""
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'name': u.name,
        'email': u.email,
        'weight': u.weight
    } for u in users])

@app.route("/api/muscle-groups", methods=['GET'])
def get_muscle_groups():
    """Get all muscle groups for dropdown lists"""
    groups = MuscleGroup.query.all()
    return jsonify([{
        'id': g.id,
        'name': g.name,
        'description': g.description
    } for g in groups])

@app.route("/api/exercise-types", methods=['GET'])
def get_exercise_types():
    """Get all exercise types for dropdown lists"""
    muscle_group_id = request.args.get('muscle_group_id')
    
    query = ExerciseType.query
    if muscle_group_id:
        query = query.filter_by(muscle_group_id=int(muscle_group_id))
    
    exercises = query.all()
    return jsonify([{
        'id': e.id,
        'name': e.name,
        'muscle_group_id': e.muscle_group_id,
        'muscle_group_name': e.muscle_group.name if e.muscle_group else None,
        'description': e.description,
        'is_bodyweight': e.is_bodyweight
    } for e in exercises])

# ==================== REQUIREMENT 1: Workout CRUD ====================

@app.route("/api/workouts", methods=['GET'])
def get_workouts():
    """Get all workouts with exercises"""
    user_id = request.args.get('user_id')
    
    query = Workout.query
    if user_id:
        query = query.filter_by(user_id=int(user_id))
    
    workouts = query.order_by(Workout.date.desc()).all()
    result = []
    
    for w in workouts:
        exercises_data = []
        total_volume = 0
        
        for we in w.exercises:
            volume = we.sets * we.reps * we.weight
            total_volume += volume
            exercises_data.append({
                'id': we.id,
                'exercise_type_id': we.exercise_type_id,
                'exercise_name': we.exercise_type.name if we.exercise_type else None,
                'muscle_group': we.exercise_type.muscle_group.name if we.exercise_type and we.exercise_type.muscle_group else None,
                'sets': we.sets,
                'reps': we.reps,
                'weight': we.weight,
                'volume': volume,
                'notes': we.notes
            })
        
        result.append({
            'id': w.id,
            'user_id': w.user_id,
            'user_name': w.user.name if w.user else None,
            'date': w.date.isoformat() if w.date else None,
            'duration_minutes': w.duration_minutes,
            'notes': w.notes,
            'exercises': exercises_data,
            'total_volume': total_volume,
            'exercise_count': len(exercises_data)
        })
    
    return jsonify(result)

@app.route("/api/workouts/<int:workout_id>", methods=['GET'])
def get_workout(workout_id):
    """Get a specific workout"""
    w = Workout.query.get_or_404(workout_id)
    
    exercises_data = []
    total_volume = 0
    
    for we in w.exercises:
        volume = we.sets * we.reps * we.weight
        total_volume += volume
        exercises_data.append({
            'id': we.id,
            'exercise_type_id': we.exercise_type_id,
            'exercise_name': we.exercise_type.name if we.exercise_type else None,
            'muscle_group': we.exercise_type.muscle_group.name if we.exercise_type and we.exercise_type.muscle_group else None,
            'sets': we.sets,
            'reps': we.reps,
            'weight': we.weight,
            'volume': volume,
            'notes': we.notes
        })
    
    return jsonify({
        'id': w.id,
        'user_id': w.user_id,
        'user_name': w.user.name if w.user else None,
        'date': w.date.isoformat() if w.date else None,
        'duration_minutes': w.duration_minutes,
        'notes': w.notes,
        'exercises': exercises_data,
        'total_volume': total_volume,
        'exercise_count': len(exercises_data)
    })

@app.route("/api/workouts", methods=['POST'])
def create_workout():
    """Create a new workout with exercises"""
    data = request.json
    
    # Validate required fields
    user_id = parse_int(data.get('user_id'))
    workout_date = parse_date(data.get('date'))
    if user_id is None or workout_date is None:
        return jsonify({'error': 'Missing or invalid required fields: user_id, date'}), 400
    
    # Check if user exists
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        with db.session.begin():
            # Create workout
            workout = Workout(
                user_id=user_id,
                date=workout_date,
                duration_minutes=parse_int(data.get('duration_minutes')),
                notes=data.get('notes', '')
            )
            db.session.add(workout)
            db.session.flush()  # Get the workout ID
            
            # Add exercises if provided
            if 'exercises' in data and data['exercises']:
                for ex_data in data['exercises']:
                    exercise_type_id = parse_int(ex_data.get('exercise_type_id'))
                    sets = parse_int(ex_data.get('sets'))
                    reps = parse_int(ex_data.get('reps'))
                    weight = parse_float(ex_data.get('weight', 0.0)) or 0.0
                    
                    if exercise_type_id is None or sets is None or reps is None:
                        continue
                    
                    exercise = WorkoutExercise(
                        workout_id=workout.id,
                        exercise_type_id=exercise_type_id,
                        sets=sets,
                        reps=reps,
                        weight=weight,
                        notes=ex_data.get('notes', '')
                    )
                    db.session.add(exercise)
        return jsonify({'id': workout.id, 'message': 'Workout created successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create workout'}), 500

@app.route("/api/workouts/<int:workout_id>", methods=['PUT'])
def update_workout(workout_id):
    """Update an existing workout"""
    workout = Workout.query.get_or_404(workout_id)
    data = request.json
    
    try:
        with db.session.begin():
            # Update workout fields
            if 'date' in data:
                new_date = parse_date(data['date'])
                if new_date:
                    workout.date = new_date
            if 'duration_minutes' in data:
                workout.duration_minutes = parse_int(data['duration_minutes'])
            if 'notes' in data:
                workout.notes = data['notes']
            
            # Update exercises if provided
            if 'exercises' in data:
                WorkoutExercise.query.filter_by(workout_id=workout_id).delete()
                for ex_data in data['exercises']:
                    exercise_type_id = parse_int(ex_data.get('exercise_type_id'))
                    sets = parse_int(ex_data.get('sets'))
                    reps = parse_int(ex_data.get('reps'))
                    weight = parse_float(ex_data.get('weight', 0.0)) or 0.0
                    
                    if exercise_type_id is None or sets is None or reps is None:
                        continue
                    
                    exercise = WorkoutExercise(
                        workout_id=workout_id,
                        exercise_type_id=exercise_type_id,
                        sets=sets,
                        reps=reps,
                        weight=weight,
                        notes=ex_data.get('notes', '')
                    )
                    db.session.add(exercise)
        return jsonify({'message': 'Workout updated successfully'})
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Failed to update workout'}), 500

@app.route("/api/workouts/<int:workout_id>", methods=['DELETE'])
def delete_workout(workout_id):
    """Delete a workout"""
    workout = Workout.query.get_or_404(workout_id)
    db.session.delete(workout)
    db.session.commit()
    return jsonify({'message': 'Workout deleted successfully'})

# ==================== REQUIREMENT 2: Workout Reports ====================

@app.route("/api/reports/workouts", methods=['GET'])
def get_workout_report():
    """Get workout report with filtering and statistics"""
    # Get filter parameters
    user_id = request.args.get('user_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    muscle_group_id = request.args.get('muscle_group_id')
    exercise_type_id = request.args.get('exercise_type_id')
    
    # Build query
    query = Workout.query
    
    if user_id:
        query = query.filter(Workout.user_id == int(user_id))
    if start_date:
        query = query.filter(Workout.date >= datetime.fromisoformat(start_date).date())
    if end_date:
        query = query.filter(Workout.date <= datetime.fromisoformat(end_date).date())
    
    workouts = query.all()
    
    # Filter by exercise or muscle group if specified
    filtered_workouts = []
    for w in workouts:
        include_workout = True
        
        if muscle_group_id or exercise_type_id:
            has_matching_exercise = False
            for we in w.exercises:
                if exercise_type_id and we.exercise_type_id == int(exercise_type_id):
                    has_matching_exercise = True
                    break
                if muscle_group_id and we.exercise_type.muscle_group_id == int(muscle_group_id):
                    has_matching_exercise = True
                    break
            
            include_workout = has_matching_exercise
        
        if include_workout:
            filtered_workouts.append(w)
    
    workouts = filtered_workouts
    
    # Calculate statistics
    total_workouts = len(workouts)
    total_duration = sum(w.duration_minutes for w in workouts if w.duration_minutes)
    avg_duration = total_duration / total_workouts if total_workouts > 0 else 0
    
    total_volume = 0
    total_exercises = 0
    exercise_frequency = {}
    muscle_group_frequency = {}
    
    for w in workouts:
        for we in w.exercises:
            volume = we.sets * we.reps * we.weight
            total_volume += volume
            total_exercises += 1
            
            # Track exercise frequency
            ex_name = we.exercise_type.name if we.exercise_type else 'Unknown'
            exercise_frequency[ex_name] = exercise_frequency.get(ex_name, 0) + 1
            
            # Track muscle group frequency
            if we.exercise_type and we.exercise_type.muscle_group:
                mg_name = we.exercise_type.muscle_group.name
                muscle_group_frequency[mg_name] = muscle_group_frequency.get(mg_name, 0) + 1
    
    avg_volume_per_workout = total_volume / total_workouts if total_workouts > 0 else 0
    avg_exercises_per_workout = total_exercises / total_workouts if total_workouts > 0 else 0
    
    # Get top exercises
    top_exercises = sorted(exercise_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Build workout list
    workout_list = []
    for w in workouts:
        exercises_data = []
        workout_volume = 0
        
        for we in w.exercises:
            # Apply exercise filter
            if exercise_type_id and we.exercise_type_id != int(exercise_type_id):
                continue
            if muscle_group_id and we.exercise_type.muscle_group_id != int(muscle_group_id):
                continue
            
            volume = we.sets * we.reps * we.weight
            workout_volume += volume
            exercises_data.append({
                'exercise_name': we.exercise_type.name if we.exercise_type else None,
                'muscle_group': we.exercise_type.muscle_group.name if we.exercise_type and we.exercise_type.muscle_group else None,
                'sets': we.sets,
                'reps': we.reps,
                'weight': we.weight,
                'volume': volume
            })
        
        workout_list.append({
            'id': w.id,
            'date': w.date.isoformat() if w.date else None,
            'duration_minutes': w.duration_minutes,
            'exercises': exercises_data,
            'total_volume': workout_volume,
            'exercise_count': len(exercises_data)
        })
    
    return jsonify({
        'statistics': {
            'total_workouts': total_workouts,
            'total_duration_minutes': total_duration,
            'average_duration_minutes': round(avg_duration, 2),
            'total_volume': round(total_volume, 2),
            'average_volume_per_workout': round(avg_volume_per_workout, 2),
            'total_exercises_performed': total_exercises,
            'average_exercises_per_workout': round(avg_exercises_per_workout, 2),
            'top_exercises': [{'name': name, 'count': count} for name, count in top_exercises],
            'muscle_group_distribution': muscle_group_frequency
        },
        'workouts': workout_list
    })

@app.route("/api/reports/progress/<int:exercise_type_id>", methods=['GET'])
def get_exercise_progress(exercise_type_id):
    """Get progress report for a specific exercise over time"""
    user_id = request.args.get('user_id')
    
    # Build query
    query = db.session.query(WorkoutExercise, Workout).join(
        Workout, WorkoutExercise.workout_id == Workout.id
    ).filter(WorkoutExercise.exercise_type_id == exercise_type_id)
    
    if user_id:
        query = query.filter(Workout.user_id == int(user_id))
    
    results = query.order_by(Workout.date).all()
    
    progress_data = []
    for we, w in results:
        max_weight = we.weight
        one_rep_max = max_weight * (1 + we.reps / 30.0) if we.reps > 0 else max_weight
        
        progress_data.append({
            'date': w.date.isoformat() if w.date else None,
            'sets': we.sets,
            'reps': we.reps,
            'weight': we.weight,
            'volume': we.sets * we.reps * we.weight,
            'estimated_1rm': round(one_rep_max, 2)
        })
    
    exercise = ExerciseType.query.get(exercise_type_id)
    
    return jsonify({
        'exercise_name': exercise.name if exercise else 'Unknown',
        'muscle_group': exercise.muscle_group.name if exercise and exercise.muscle_group else None,
        'progress': progress_data
    })

# ==================== DATABASE INITIALIZATION ====================

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        # Drop all tables and recreate (for fresh start)
        db.drop_all()
        db.create_all()
        
        print("Creating muscle groups...")
        # Create muscle groups
        muscle_groups = [
            MuscleGroup(name='Chest', description='Chest muscles - pectorals'),
            MuscleGroup(name='Back', description='Back muscles - lats, traps, rhomboids'),
            MuscleGroup(name='Legs', description='Leg muscles - quads, hamstrings, glutes, calves'),
            MuscleGroup(name='Shoulders', description='Shoulder muscles - deltoids'),
            MuscleGroup(name='Arms', description='Arm muscles - biceps, triceps, forearms'),
            MuscleGroup(name='Core', description='Core muscles - abs, obliques'),
            MuscleGroup(name='Cardio', description='Cardiovascular exercises')
        ]
        db.session.add_all(muscle_groups)
        db.session.flush()
        
        print("Creating exercise types...")
        # Create exercise types
        exercises = [
            # Chest
            ExerciseType(name='Bench Press', muscle_group_id=muscle_groups[0].id, description='Barbell bench press'),
            ExerciseType(name='Incline Dumbbell Press', muscle_group_id=muscle_groups[0].id, description='Incline press with dumbbells'),
            ExerciseType(name='Push-ups', muscle_group_id=muscle_groups[0].id, description='Bodyweight push-ups', is_bodyweight=True),
            ExerciseType(name='Cable Flyes', muscle_group_id=muscle_groups[0].id, description='Cable chest flyes'),
            
            # Back
            ExerciseType(name='Deadlift', muscle_group_id=muscle_groups[1].id, description='Barbell deadlift'),
            ExerciseType(name='Pull-ups', muscle_group_id=muscle_groups[1].id, description='Pull-ups', is_bodyweight=True),
            ExerciseType(name='Barbell Rows', muscle_group_id=muscle_groups[1].id, description='Bent-over barbell rows'),
            ExerciseType(name='Lat Pulldown', muscle_group_id=muscle_groups[1].id, description='Lat pulldown machine'),
            
            # Legs
            ExerciseType(name='Squat', muscle_group_id=muscle_groups[2].id, description='Barbell back squat'),
            ExerciseType(name='Romanian Deadlift', muscle_group_id=muscle_groups[2].id, description='RDL for hamstrings'),
            ExerciseType(name='Leg Press', muscle_group_id=muscle_groups[2].id, description='Leg press machine'),
            ExerciseType(name='Lunges', muscle_group_id=muscle_groups[2].id, description='Walking or stationary lunges'),
            ExerciseType(name='Calf Raises', muscle_group_id=muscle_groups[2].id, description='Standing calf raises'),
            
            # Shoulders
            ExerciseType(name='Overhead Press', muscle_group_id=muscle_groups[3].id, description='Standing barbell press'),
            ExerciseType(name='Lateral Raises', muscle_group_id=muscle_groups[3].id, description='Dumbbell lateral raises'),
            ExerciseType(name='Face Pulls', muscle_group_id=muscle_groups[3].id, description='Cable face pulls'),
            
            # Arms
            ExerciseType(name='Barbell Curl', muscle_group_id=muscle_groups[4].id, description='Standing barbell curl'),
            ExerciseType(name='Tricep Dips', muscle_group_id=muscle_groups[4].id, description='Bodyweight or weighted dips', is_bodyweight=True),
            ExerciseType(name='Hammer Curls', muscle_group_id=muscle_groups[4].id, description='Dumbbell hammer curls'),
            ExerciseType(name='Skull Crushers', muscle_group_id=muscle_groups[4].id, description='Lying tricep extensions'),
            
            # Core
            ExerciseType(name='Plank', muscle_group_id=muscle_groups[5].id, description='Plank hold', is_bodyweight=True),
            ExerciseType(name='Hanging Leg Raises', muscle_group_id=muscle_groups[5].id, description='Hanging leg raises', is_bodyweight=True),
            ExerciseType(name='Russian Twists', muscle_group_id=muscle_groups[5].id, description='Weighted russian twists'),
            
            # Cardio
            ExerciseType(name='Running', muscle_group_id=muscle_groups[6].id, description='Treadmill or outdoor running', is_bodyweight=True),
            ExerciseType(name='Cycling', muscle_group_id=muscle_groups[6].id, description='Stationary bike or outdoor cycling', is_bodyweight=True),
        ]
        db.session.add_all(exercises)
        db.session.flush()
        
        print("Creating sample user...")
        # Create a sample user
        user = User(name='Anthony McCrovitz', email='anthony@example.com', weight=180.0)
        db.session.add(user)
        db.session.flush()
        
        print("Creating sample workouts...")
        # Create sample workouts
        today = date.today()
        
        # Workout 1 - Push day (7 days ago)
        workout1 = Workout(
            user_id=user.id,
            date=today - timedelta(days=7),
            duration_minutes=75,
            notes='Great push day, felt strong!'
        )
        db.session.add(workout1)
        db.session.flush()
        
        workout1_exercises = [
            WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[0].id, sets=4, reps=8, weight=185),  # Bench
            WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[1].id, sets=3, reps=10, weight=65),  # Incline DB
            WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[13].id, sets=4, reps=8, weight=95),  # OHP
            WorkoutExercise(workout_id=workout1.id, exercise_type_id=exercises[17].id, sets=3, reps=12, weight=0),  # Dips
        ]
        db.session.add_all(workout1_exercises)
        
        # Workout 2 - Pull day (5 days ago)
        workout2 = Workout(
            user_id=user.id,
            date=today - timedelta(days=5),
            duration_minutes=80,
            notes='Back day - focused on form'
        )
        db.session.add(workout2)
        db.session.flush()
        
        workout2_exercises = [
            WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[4].id, sets=4, reps=5, weight=275),  # Deadlift
            WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[5].id, sets=4, reps=8, weight=0),  # Pull-ups
            WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[6].id, sets=4, reps=10, weight=135),  # Rows
            WorkoutExercise(workout_id=workout2.id, exercise_type_id=exercises[16].id, sets=3, reps=12, weight=50),  # Curls
        ]
        db.session.add_all(workout2_exercises)
        
        # Workout 3 - Leg day (3 days ago)
        workout3 = Workout(
            user_id=user.id,
            date=today - timedelta(days=3),
            duration_minutes=90,
            notes='Leg day - tough but good'
        )
        db.session.add(workout3)
        db.session.flush()
        
        workout3_exercises = [
            WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[8].id, sets=5, reps=5, weight=225),  # Squat
            WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[9].id, sets=4, reps=8, weight=185),  # RDL
            WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[10].id, sets=3, reps=12, weight=400),  # Leg Press
            WorkoutExercise(workout_id=workout3.id, exercise_type_id=exercises[12].id, sets=3, reps=15, weight=90),  # Calf Raises
        ]
        db.session.add_all(workout3_exercises)
        
        # Workout 4 - Upper body (1 day ago)
        workout4 = Workout(
            user_id=user.id,
            date=today - timedelta(days=1),
            duration_minutes=70,
            notes='Upper body hypertrophy work'
        )
        db.session.add(workout4)
        db.session.flush()
        
        workout4_exercises = [
            WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[0].id, sets=3, reps=12, weight=165),  # Bench
            WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[7].id, sets=3, reps=10, weight=140),  # Lat Pulldown
            WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[14].id, sets=3, reps=15, weight=25),  # Lateral Raises
            WorkoutExercise(workout_id=workout4.id, exercise_type_id=exercises[18].id, sets=3, reps=12, weight=35),  # Hammer Curls
        ]
        db.session.add_all(workout4_exercises)

        db.session.commit()
        print("✓ Database initialized with sample data!")
        print(f"  - {len(muscle_groups)} muscle groups")
        print(f"  - {len(exercises)} exercise types")
        print(f"  - 1 user ({user.name})")
        print(f"  - 4 sample workouts")

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
