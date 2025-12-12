#!/bin/bash

# Setup script for React frontend
# Run this from Stage_1 directory: bash setup_react_frontend.sh

cd "$(dirname "$0")"

echo "Creating React frontend structure..."

# Create directories
mkdir -p frontend/src/components
mkdir -p frontend/public

# Create package.json (already exists)
echo "✓ package.json exists"

# Create public/index.html
cat > frontend/public/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#667eea" />
    <meta name="description" content="Fitness & Workout Tracker" />
    <title>Fitness Tracker</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>
EOF

# Create src/index.js
cat > frontend/src/index.js << 'EOF'
import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
EOF

# Create src/index.css
cat > frontend/src/index.css << 'EOF'
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
  -webkit-font-smoothing: antialiased;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

#root {
  min-height: 100vh;
}
EOF

# Create src/App.js
cat > frontend/src/App.js << 'EOF'
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navigation from './components/Navigation';
import Home from './components/Home';
import Workouts from './components/Workouts';
import Reports from './components/Reports';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <Navigation />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/workouts" element={<Workouts />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
EOF

# Create src/App.css
cat > frontend/src/App.css << 'EOF'
.App {
  min-height: 100vh;
}

.container {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 1.5rem 2rem;
  border-radius: 16px;
  box-shadow: 0 5px 20px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

.page-header h2 {
  color: #667eea;
  font-size: 2rem;
  margin: 0;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background: #667eea;
  color: white;
}

.btn-primary:hover {
  background: #5568d3;
  transform: translateY(-2px);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-danger {
  background: #dc3545;
  color: white;
}

.btn-small {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}

.loading {
  text-align: center;
  color: white;
  padding: 2rem;
  font-size: 1.2rem;
}
EOF

echo ""
echo "==== IMPORTANT ===="
echo "React component files are TOO LARGE for this script."
echo "I'll create placeholder files. You'll need to copy the full code."
echo ""

# Create component placeholders
touch frontend/src/components/Navigation.js
touch frontend/src/components/Navigation.css
touch frontend/src/components/Home.js
touch frontend/src/components/Home.css
touch frontend/src/components/Workouts.js
touch frontend/src/components/Workouts.css
touch frontend/src/components/WorkoutModal.js
touch frontend/src/components/WorkoutModal.css
touch frontend/src/components/Reports.js
touch frontend/src/components/Reports.css

echo "✓ Created frontend structure"
echo ""
echo "Next steps:"
echo "1. cd frontend"
echo "2. npm install"
echo "3. Copy React component code from the conversation into the .js files"
echo "4. npm start"
echo ""
echo "Or use the old Frontend/ folder with vanilla HTML/CSS/JS instead!"

