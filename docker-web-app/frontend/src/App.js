import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

function App() {
  const [users, setUsers] = useState([]);
  const [health, setHealth] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [newUser, setNewUser] = useState({ name: '', email: '', age: '' });

  useEffect(() => {
    fetchUsers();
    fetchHealth();
    
    // Set up health check interval
    const healthInterval = setInterval(fetchHealth, 30000);
    
    return () => clearInterval(healthInterval);
  }, []);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/users`);
      setUsers(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching users:', err);
      setError('Failed to fetch users');
    } finally {
      setLoading(false);
    }
  };

  const fetchHealth = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/health`);
      setHealth(response.data);
    } catch (err) {
      console.error('Health check failed:', err);
      setHealth({ status: 'unhealthy', error: err.message });
    }
  };

  const createUser = async (e) => {
    e.preventDefault();
    if (!newUser.name || !newUser.email) return;
    
    try {
      const userData = {
        name: newUser.name,
        email: newUser.email,
        ...(newUser.age && { age: parseInt(newUser.age) })
      };
      
      await axios.post(`${API_BASE_URL}/users`, userData);
      setNewUser({ name: '', email: '', age: '' });
      fetchUsers();
    } catch (err) {
      console.error('Error creating user:', err);
      setError('Failed to create user');
    }
  };

  const deleteUser = async (userId) => {
    try {
      await axios.delete(`${API_BASE_URL}/users/${userId}`);
      fetchUsers();
    } catch (err) {
      console.error('Error deleting user:', err);
      setError('Failed to delete user');
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>DevOps Web Application Stack (Python)</h1>
        
        {/* Health Status */}
        <div className={`health-status ${health.status}`}>
          <span>Status: {health.status || 'Unknown'}</span>
          {health.services && (
            <div className="service-status">
              <span>DB: {health.services.database?.status || 'Unknown'}</span>
              <span>Cache: {health.services.cache?.status || 'Unknown'}</span>
            </div>
          )}
          {health.response_time && <span>Response: {health.response_time}ms</span>}
        </div>
      </header>

      <main className="main-content">
        {error && (
          <div className="error-message">
            {error}
            <button onClick={() => setError(null)}>×</button>
          </div>
        )}

        {/* User Creation Form */}
        <section className="user-form">
          <h2>Add New User</h2>
          <form onSubmit={createUser}>
            <div className="form-group">
              <input
                type="text"
                placeholder="Name"
                value={newUser.name}
                onChange={(e) => setNewUser({ ...newUser, name: e.target.value })}
                required
              />
              <input
                type="email"
                placeholder="Email"
                value={newUser.email}
                onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                required
              />
              <input
                type="number"
                placeholder="Age (optional)"
                value={newUser.age}
                onChange={(e) => setNewUser({ ...newUser, age: e.target.value })}
                min="0"
                max="120"
              />
              <button type="submit">Add User</button>
            </div>
          </form>
        </section>

        {/* Users List */}
        <section className="users-list">
          <h2>Users ({users.length})</h2>
          {loading ? (
            <div className="loading">Loading users...</div>
          ) : (
            <div className="users-grid">
              {users.map(user => (
                <div key={user.id} className="user-card">
                  <h3>{user.name}</h3>
                  <p>{user.email}</p>
                  {user.age && <p>Age: {user.age}</p>}
                  <small>Created: {new Date(user.created_at).toLocaleDateString()}</small>
                  <button 
                    onClick={() => deleteUser(user.id)}
                    className="delete-btn"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* System Metrics */}
        <section className="metrics">
          <h2>System Metrics</h2>
          <div className="metrics-grid">
            <div className="metric">
              <span className="metric-value">{users.length}</span>
              <span className="metric-label">Total Users</span>
            </div>
            <div className="metric">
              <span className="metric-value">{health.status === 'healthy' ? '✓' : '✗'}</span>
              <span className="metric-label">Health Status</span>
            </div>
            {health.system && (
              <>
                <div className="metric">
                  <span className="metric-value">{Math.round(health.system.cpu_percent)}%</span>
                  <span className="metric-label">CPU Usage</span>
                </div>
                <div className="metric">
                  <span className="metric-value">{Math.round(health.system.memory_percent)}%</span>
                  <span className="metric-label">Memory Usage</span>
                </div>
              </>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;