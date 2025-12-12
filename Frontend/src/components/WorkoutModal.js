import React, { useState, useEffect } from 'react';
import './WorkoutModal.css';

const API_BASE = '/api';

function WorkoutModal({ workout, onClose }) {
  const [exerciseTypes, setExerciseTypes] = useState([]);
  const [formData, setFormData] = useState({
    date: workout?.date || new Date().toISOString().split('T')[0],
    duration_minutes: workout?.duration_minutes || '',
    notes: workout?.notes || '',
    exercises: workout?.exercises || [{
      exercise_type_id: '',
      sets: '',
      reps: '',
      weight: '',
      notes: ''
    }]
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExerciseTypes();
  }, []);

  const loadExerciseTypes = async () => {
    try {
      const response = await fetch(`${API_BASE}/exercise-types`);
      const data = await response.json();
      setExerciseTypes(data);
      setLoading(false);
    } catch (error) {
      console.error('Error loading exercise types:', error);
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const exercises = formData.exercises.filter(ex => ex.exercise_type_id);
    
    if (exercises.length === 0) {
      alert('Please add at least one exercise');
      return;
    }

    const data = {
      user_id: 1,
      date: formData.date,
      duration_minutes: formData.duration_minutes ? parseInt(formData.duration_minutes) : null,
      notes: formData.notes,
      exercises: exercises.map(ex => ({
        exercise_type_id: parseInt(ex.exercise_type_id),
        sets: parseInt(ex.sets),
        reps: parseInt(ex.reps),
        weight: parseFloat(ex.weight) || 0,
        notes: ex.notes
      }))
    };

    try {
      const url = workout ? `${API_BASE}/workouts/${workout.id}` : `${API_BASE}/workouts`;
      const method = workout ? 'PUT' : 'POST';

      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      });

      if (response.ok) {
        onClose(true); // true = refresh the list
      } else {
        const error = await response.json();
        alert('Error saving workout: ' + (error.error || 'Unknown error'));
      }
    } catch (error) {
      console.error('Error saving workout:', error);
      alert('Error saving workout');
    }
  };

  const addExerciseRow = () => {
    setFormData({
      ...formData,
      exercises: [
        ...formData.exercises,
        { exercise_type_id: '', sets: '', reps: '', weight: '', notes: '' }
      ]
    });
  };

  const removeExerciseRow = (index) => {
    const newExercises = formData.exercises.filter((_, i) => i !== index);
    setFormData({ ...formData, exercises: newExercises });
  };

  const updateExercise = (index, field, value) => {
    const newExercises = [...formData.exercises];
    newExercises[index][field] = value;
    setFormData({ ...formData, exercises: newExercises });
  };

  return (
    <div className="modal-overlay" onClick={() => onClose(false)}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <button className="close-button" onClick={() => onClose(false)}>&times;</button>
        
        <h3>{workout ? 'Edit Workout' : 'Add New Workout'}</h3>

        {loading ? (
          <div className="loading">Loading exercise types...</div>
        ) : (
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Date:</label>
              <input
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                required
              />
            </div>

            <div className="form-group">
              <label>Duration (minutes):</label>
              <input
                type="number"
                value={formData.duration_minutes}
                onChange={(e) => setFormData({ ...formData, duration_minutes: e.target.value })}
                min="1"
              />
            </div>

            <div className="form-group">
              <label>Notes:</label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                rows="3"
              />
            </div>

            <h4>Exercises</h4>
            <p className="dynamic-note">
              <em>Note: Exercise dropdown is populated from the database</em>
            </p>

            <div className="exercises-container">
              {formData.exercises.map((exercise, index) => (
                <div key={index} className="exercise-row">
                  <select
                    value={exercise.exercise_type_id}
                    onChange={(e) => updateExercise(index, 'exercise_type_id', e.target.value)}
                    required
                  >
                    <option value="">Select exercise...</option>
                    {exerciseTypes.map(ex => (
                      <option key={ex.id} value={ex.id}>
                        {ex.name} ({ex.muscle_group_name})
                      </option>
                    ))}
                  </select>

                  <input
                    type="number"
                    placeholder="Sets"
                    value={exercise.sets}
                    onChange={(e) => updateExercise(index, 'sets', e.target.value)}
                    min="1"
                    required
                  />

                  <input
                    type="number"
                    placeholder="Reps"
                    value={exercise.reps}
                    onChange={(e) => updateExercise(index, 'reps', e.target.value)}
                    min="1"
                    required
                  />

                  <input
                    type="number"
                    placeholder="Weight (lbs)"
                    value={exercise.weight}
                    onChange={(e) => updateExercise(index, 'weight', e.target.value)}
                    min="0"
                    step="0.5"
                  />

                  <input
                    type="text"
                    placeholder="Notes (optional)"
                    value={exercise.notes}
                    onChange={(e) => updateExercise(index, 'notes', e.target.value)}
                  />

                  <button
                    type="button"
                    className="btn btn-danger btn-small"
                    onClick={() => removeExerciseRow(index)}
                    disabled={formData.exercises.length === 1}
                  >
                    Remove
                  </button>
                </div>
              ))}
            </div>

            <button type="button" className="btn btn-secondary" onClick={addExerciseRow}>
              + Add Exercise
            </button>

            <div className="modal-actions">
              <button type="button" className="btn btn-secondary" onClick={() => onClose(false)}>
                Cancel
              </button>
              <button type="submit" className="btn btn-primary">
                Save Workout
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}

export default WorkoutModal;

