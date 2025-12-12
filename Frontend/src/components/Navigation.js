import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Navigation.css';

function Navigation() {
  const location = useLocation();

  return (
    <nav className="navbar">
      <h1>💪 Fitness & Workout Tracker</h1>
      <ul>
        <li>
          <Link to="/" className={location.pathname === '/' ? 'active' : ''}>
            Home
          </Link>
        </li>
        <li>
          <Link to="/workouts" className={location.pathname === '/workouts' ? 'active' : ''}>
            My Workouts
          </Link>
        </li>
        <li>
          <Link to="/reports" className={location.pathname === '/reports' ? 'active' : ''}>
            Reports
          </Link>
        </li>
      </ul>
    </nav>
  );
}

export default Navigation;

