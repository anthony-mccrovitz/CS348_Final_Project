import React, { useState, useEffect } from 'react';

function Home() {
  const [stats, setStats] = useState({ total: 0, thisWeek: 0, volume: 0 });

  useEffect(() => {
    fetch('/api/workouts')
      .then(res => res.json())
      .then(workouts => {
        const weekAgo = new Date();
        weekAgo.setDate(weekAgo.getDate() - 7);
        const thisWeek = workouts.filter(w => new Date(w.date) >= weekAgo).length;
        const volume = workouts.reduce((sum, w) => sum + (w.total_volume || 0), 0);
        
        setStats({
          total: workouts.length,
          thisWeek: thisWeek,
          volume: Math.round(volume)
        });
      })
      .catch(err => console.error('Error:', err));
  }, []);

  return (
    <div className="container">
      <div className="card">
        <h2 style={{color: '#667eea', marginTop: 0}}>Welcome to Fitness Tracker!</h2>
        <p>Track workouts, monitor progress, and view detailed reports.</p>
        
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginTop: '2rem'}}>
          <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
            <div style={{fontSize: '2.5rem', fontWeight: 'bold'}}>{stats.total}</div>
            <div>Total Workouts</div>
          </div>
          <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
            <div style={{fontSize: '2.5rem', fontWeight: 'bold'}}>{stats.thisWeek}</div>
            <div>This Week</div>
          </div>
          <div style={{background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', padding: '1.5rem', borderRadius: '12px', color: 'white', textAlign: 'center'}}>
            <div style={{fontSize: '2.5rem', fontWeight: 'bold'}}>{stats.volume.toLocaleString()}</div>
            <div>Total Volume (lbs)</div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Home;
