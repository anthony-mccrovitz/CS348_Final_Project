import React, { useState, useEffect } from 'react';

// Allow overriding the API base (for Vercel -> Render) via env var
const API_BASE = process.env.REACT_APP_API_BASE || '';

function Workouts() {
  const [workouts, setWorkouts] = useState([]);
  const [exerciseTypes, setExerciseTypes] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    date: new Date().toISOString().split('T')[0],
    duration_minutes: '',
    notes: '',
    exercises: [{ exercise_type_id: '', sets: '', reps: '', weight: '' }]
  });

  useEffect(() => {
    loadWorkouts();
    loadExerciseTypes();
  }, []);

  const loadWorkouts = () => {
    fetch(`${API_BASE}/api/workouts`)
      .then(res => res.json())
      .then(data => setWorkouts(data))
      .catch(err => console.error('Error:', err));
  };

  const loadExerciseTypes = () => {
    fetch(`${API_BASE}/api/exercise-types`)
      .then(res => res.json())
      .then(data => setExerciseTypes(data))
      .catch(err => console.error('Error:', err));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const url = editingId ? `${API_BASE}/api/workouts/${editingId}` : `${API_BASE}/api/workouts`;
    const method = editingId ? 'PUT' : 'POST';
    
    fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_id: 1,
        date: formData.date,
        duration_minutes: formData.duration_minutes ? parseInt(formData.duration_minutes) : null,
        notes: formData.notes,
        exercises: formData.exercises.filter(e => e.exercise_type_id).map(e => ({
          exercise_type_id: parseInt(e.exercise_type_id),
          sets: parseInt(e.sets),
          reps: parseInt(e.reps),
          weight: parseFloat(e.weight) || 0
        }))
      })
    })
    .then(res => res.json())
    .then(() => {
      loadWorkouts();
      setShowModal(false);
      resetForm();
    })
    .catch(err => console.error('Error:', err));
  };

  const handleDelete = (id) => {
    if (window.confirm('Are you sure you want to delete this workout? This action cannot be undone.')) {
      fetch(`/api/workouts/${id}`, { method: 'DELETE' })
        .then(() => loadWorkouts())
        .catch(err => console.error('Error:', err));
    }
  };

  const handleEdit = (workout) => {
    setEditingId(workout.id);
    setFormData({
      date: workout.date,
      duration_minutes: workout.duration_minutes || '',
      notes: workout.notes || '',
      exercises: workout.exercises.map(e => ({
        exercise_type_id: e.exercise_type_id,
        sets: e.sets,
        reps: e.reps,
        weight: e.weight
      }))
    });
    setShowModal(true);
  };

  const resetForm = () => {
    setEditingId(null);
    setFormData({
      date: new Date().toISOString().split('T')[0],
      duration_minutes: '',
      notes: '',
      exercises: [{ exercise_type_id: '', sets: '', reps: '', weight: '' }]
    });
  };

  const addExerciseRow = () => {
    setFormData({
      ...formData,
      exercises: [...formData.exercises, { exercise_type_id: '', sets: '', reps: '', weight: '' }]
    });
  };

  const updateExercise = (index, field, value) => {
    const newExercises = [...formData.exercises];
    newExercises[index][field] = value;
    setFormData({ ...formData, exercises: newExercises });
  };

  const removeExercise = (index) => {
    const newExercises = formData.exercises.filter((_, i) => i !== index);
    setFormData({ ...formData, exercises: newExercises });
  };

  return (
    <div className="container">
      <div className="card">
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <h2 style={{margin: 0, color: '#667eea'}}>My Workouts</h2>
          <button className="btn btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
            + Add Workout
          </button>
        </div>
      </div>

      {workouts.map(workout => (
        <div key={workout.id} className="card">
          <div style={{display: 'flex', justifyContent: 'space-between'}}>
            <div>
              <h3 style={{marginTop: 0}}>{new Date(workout.date).toLocaleDateString()}</h3>
              {workout.duration_minutes && <span>⏱️ {workout.duration_minutes} min | </span>}
              <span>🏋️ {workout.exercise_count} exercises | </span>
              <span>📊 {Math.round(workout.total_volume)} lbs</span>
            </div>
            <div>
              <button className="btn btn-secondary btn-small" onClick={() => handleEdit(workout)}>Edit</button>
              <button className="btn btn-danger btn-small" onClick={() => handleDelete(workout.id)}>Delete</button>
            </div>
          </div>
          {workout.notes && <p style={{fontStyle: 'italic', color: '#666'}}>{workout.notes}</p>}
          <div style={{marginTop: '1rem'}}>
            {workout.exercises.map((ex, idx) => (
              <div key={idx} style={{padding: '0.75rem', background: '#f8f9fa', borderRadius: '8px', marginBottom: '0.5rem'}}>
                <strong>{ex.exercise_name}</strong> ({ex.muscle_group})<br/>
                {ex.sets} sets × {ex.reps} reps @ {ex.weight} lbs
              </div>
            ))}
          </div>
        </div>
      ))}

      {showModal && (
        <div style={{position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000}}>
          <div style={{background: 'white', borderRadius: '16px', padding: '2rem', width: '90%', maxWidth: '800px', maxHeight: '90vh', overflow: 'auto'}}>
            <h3 style={{marginTop: 0, color: '#667eea'}}>{editingId ? 'Edit' : 'Add'} Workout</h3>
            <p style={{color: '#764ba2', fontSize: '0.9rem'}}><em>Note: Exercise dropdown is populated from the database</em></p>
            
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Date:</label>
                <input type="date" value={formData.date} onChange={(e) => setFormData({...formData, date: e.target.value})} required />
              </div>
              
              <div className="form-group">
                <label>Duration (minutes):</label>
                <input type="number" value={formData.duration_minutes} onChange={(e) => setFormData({...formData, duration_minutes: e.target.value})} />
              </div>
              
              <div className="form-group">
                <label>Notes:</label>
                <textarea value={formData.notes} onChange={(e) => setFormData({...formData, notes: e.target.value})} rows="3" />
              </div>

              <h4 style={{color: '#764ba2'}}>Exercises</h4>
              {formData.exercises.map((ex, idx) => (
                <div key={idx} style={{display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr auto', gap: '0.5rem', marginBottom: '1rem'}}>
                  <select value={ex.exercise_type_id} onChange={(e) => updateExercise(idx, 'exercise_type_id', e.target.value)} required>
                    <option value="">Select exercise...</option>
                    {exerciseTypes.map(et => (
                      <option key={et.id} value={et.id}>{et.name} ({et.muscle_group_name})</option>
                    ))}
                  </select>
                  <input type="number" placeholder="Sets" value={ex.sets} onChange={(e) => updateExercise(idx, 'sets', e.target.value)} required />
                  <input type="number" placeholder="Reps" value={ex.reps} onChange={(e) => updateExercise(idx, 'reps', e.target.value)} required />
                  <input type="number" placeholder="Weight" value={ex.weight} onChange={(e) => updateExercise(idx, 'weight', e.target.value)} step="0.5" />
                  <button type="button" className="btn btn-danger btn-small" onClick={() => removeExercise(idx)} disabled={formData.exercises.length === 1}>×</button>
                </div>
              ))}
              
              <button type="button" className="btn btn-secondary" onClick={addExerciseRow}>+ Add Exercise</button>
              
              <div style={{marginTop: '2rem', display: 'flex', gap: '1rem', justifyContent: 'flex-end'}}>
                <button type="button" className="btn btn-secondary" onClick={() => { setShowModal(false); resetForm(); }}>Cancel</button>
                <button type="submit" className="btn btn-primary">Save Workout</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Workouts;
