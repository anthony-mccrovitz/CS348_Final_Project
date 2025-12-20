import React, { useState, useEffect } from 'react';

// Allow overriding the API base (for Vercel -> Render) via env var
const API_BASE = process.env.REACT_APP_API_BASE || '';

function Reports() {
  const [muscleGroups, setMuscleGroups] = useState([]);
  const [exerciseTypes, setExerciseTypes] = useState([]);
  const [filters, setFilters] = useState({
    startDate: '',
    endDate: '',
    muscleGroupId: '',
    exerciseTypeId: ''
  });
  const [report, setReport] = useState(null);

  useEffect(() => {
    const today = new Date();
    const thirtyDaysAgo = new Date();
    thirtyDaysAgo.setDate(today.getDate() - 30);
    
    setFilters({
      startDate: thirtyDaysAgo.toISOString().split('T')[0],
      endDate: today.toISOString().split('T')[0],
      muscleGroupId: '',
      exerciseTypeId: ''
    });

    // Load dropdowns from database
    fetch(`${API_BASE}/api/muscle-groups`)
      .then(res => res.json())
      .then(data => setMuscleGroups(data))
      .catch(err => console.error('Error:', err));

    fetch(`${API_BASE}/api/exercise-types`)
      .then(res => res.json())
      .then(data => setExerciseTypes(data))
      .catch(err => console.error('Error:', err));
  }, []);

  const generateReport = (e) => {
    e.preventDefault();
    
    const params = new URLSearchParams({ user_id: '1' });
    if (filters.startDate) params.append('start_date', filters.startDate);
    if (filters.endDate) params.append('end_date', filters.endDate);
    if (filters.muscleGroupId) params.append('muscle_group_id', filters.muscleGroupId);
    if (filters.exerciseTypeId) params.append('exercise_type_id', filters.exerciseTypeId);

    fetch(`${API_BASE}/api/reports/workouts?${params.toString()}`)
      .then(res => res.json())
      .then(data => setReport(data))
      .catch(err => console.error('Error:', err));
  };

  return (
    <div className="container">
      <div className="card">
        <h2 style={{marginTop: 0, color: '#667eea'}}>Workout Reports</h2>
        <p style={{color: '#764ba2'}}><em>Note: Dropdown lists are populated dynamically from the database</em></p>
        
        <form onSubmit={generateReport}>
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1rem'}}>
            <div className="form-group">
              <label>Start Date:</label>
              <input type="date" value={filters.startDate} onChange={(e) => setFilters({...filters, startDate: e.target.value})} />
            </div>
            <div className="form-group">
              <label>End Date:</label>
              <input type="date" value={filters.endDate} onChange={(e) => setFilters({...filters, endDate: e.target.value})} />
            </div>
            <div className="form-group">
              <label>Muscle Group:</label>
              <select value={filters.muscleGroupId} onChange={(e) => setFilters({...filters, muscleGroupId: e.target.value})}>
                <option value="">All Muscle Groups</option>
                {muscleGroups.map(mg => (
                  <option key={mg.id} value={mg.id}>{mg.name}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Exercise Type:</label>
              <select value={filters.exerciseTypeId} onChange={(e) => setFilters({...filters, exerciseTypeId: e.target.value})}>
                <option value="">All Exercises</option>
                {exerciseTypes.map(et => (
                  <option key={et.id} value={et.id}>{et.name} ({et.muscle_group_name})</option>
                ))}
              </select>
            </div>
          </div>
          <button type="submit" className="btn btn-primary">Generate Report</button>
        </form>
      </div>

      {report && (
        <>
          <div className="card">
            <h3 style={{marginTop: 0, color: '#667eea'}}>📊 Statistics</h3>
            <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem'}}>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{report.statistics.total_workouts}</div>
                <div>Total Workouts</div>
              </div>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{report.statistics.average_duration_minutes || '-'}</div>
                <div>Avg Duration (min)</div>
              </div>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{Math.round(report.statistics.total_volume).toLocaleString()}</div>
                <div>Total Volume (lbs)</div>
              </div>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{Math.round(report.statistics.average_volume_per_workout).toLocaleString()}</div>
                <div>Avg Volume/Workout</div>
              </div>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{report.statistics.total_exercises_performed}</div>
                <div>Total Exercises</div>
              </div>
              <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
                <div style={{fontSize: '2rem', fontWeight: 'bold'}}>{report.statistics.average_exercises_per_workout.toFixed(1)}</div>
                <div>Avg Exercises/Workout</div>
              </div>
            </div>

            {report.statistics.top_exercises && report.statistics.top_exercises.length > 0 && (
              <div style={{marginTop: '2rem', padding: '1.5rem', background: '#f8f9fa', borderRadius: '12px'}}>
                <h4 style={{marginTop: 0, color: '#764ba2'}}>🏆 Top Exercises</h4>
                {report.statistics.top_exercises.map((ex, idx) => (
                  <div key={idx} style={{padding: '0.75rem', background: 'white', borderRadius: '8px', marginBottom: '0.5rem', display: 'flex', alignItems: 'center'}}>
                    <span style={{fontSize: '1.5rem', fontWeight: 'bold', color: '#667eea', minWidth: '40px'}}>#{idx + 1}</span>
                    <span style={{flex: 1, fontWeight: 600}}>{ex.name}</span>
                    <span style={{color: '#666'}}>{ex.count} times</span>
                  </div>
                ))}
              </div>
            )}

            {report.statistics.muscle_group_distribution && Object.keys(report.statistics.muscle_group_distribution).length > 0 && (
              <div style={{marginTop: '2rem', padding: '1.5rem', background: '#f8f9fa', borderRadius: '12px'}}>
                <h4 style={{marginTop: 0, color: '#764ba2'}}>💪 Muscle Group Distribution</h4>
                {Object.entries(report.statistics.muscle_group_distribution).sort((a, b) => b[1] - a[1]).map(([muscle, count]) => {
                  const total = Object.values(report.statistics.muscle_group_distribution).reduce((sum, val) => sum + val, 0);
                  const percentage = ((count / total) * 100).toFixed(1);
                  return (
                    <div key={muscle} style={{marginBottom: '1rem'}}>
                      <div style={{fontWeight: 600, marginBottom: '0.5rem'}}>{muscle}</div>
                      <div style={{position: 'relative', background: '#e0e0e0', borderRadius: '8px', height: '30px', overflow: 'hidden'}}>
                        <div style={{background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)', height: '100%', width: `${percentage}%`, transition: 'width 0.3s ease'}}></div>
                        <span style={{position: 'absolute', top: '50%', left: '10px', transform: 'translateY(-50%)', color: 'white', fontWeight: 600, textShadow: '0 1px 3px rgba(0,0,0,0.3)'}}>
                          {count} ({percentage}%)
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          <div className="card">
            <h3 style={{marginTop: 0, color: '#667eea'}}>Filtered Workouts</h3>
            {report.workouts.length === 0 ? (
              <p style={{color: '#999', textAlign: 'center'}}>No workouts found matching your filters.</p>
            ) : (
              report.workouts.map((workout, idx) => (
                <div key={idx} style={{padding: '1rem', background: '#f8f9fa', borderRadius: '12px', marginBottom: '1rem'}}>
                  <h4 style={{marginTop: 0}}>{new Date(workout.date).toLocaleDateString()}</h4>
                  {workout.duration_minutes && <span>⏱️ {workout.duration_minutes} min | </span>}
                  <span>🏋️ {workout.exercise_count} exercises | </span>
                  <span>📊 {Math.round(workout.total_volume)} lbs</span>
                  <div style={{marginTop: '1rem'}}>
                    {workout.exercises.map((ex, exIdx) => (
                      <div key={exIdx} style={{padding: '0.75rem', background: 'white', borderRadius: '8px', marginBottom: '0.5rem'}}>
                        <strong>{ex.exercise_name}</strong> ({ex.muscle_group})<br/>
                        {ex.sets} sets × {ex.reps} reps @ {ex.weight} lbs (Volume: {Math.round(ex.volume)} lbs)
                      </div>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default Reports;
