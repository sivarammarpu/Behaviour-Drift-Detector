import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  const [user, setUser] = useState(null);

  return (
    <div className="App">
      <header className="App-header">
        <h1>Behaviour Drift Detector</h1>
      </header>
      <main>
        {!user ? (
          <div className="login-mock">
            <h2>Therapist Portal</h2>
            <button onClick={() => setUser({ name: "Dr. Smith", role: "therapist" })}>
              Login as Dr. Smith
            </button>
          </div>
        ) : (
          <Dashboard user={user} onLogout={() => setUser(null)} />
        )}
      </main>
    </div>
  );
}

export default App;
