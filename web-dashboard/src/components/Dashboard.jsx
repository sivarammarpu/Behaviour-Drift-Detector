import React, { useState, useEffect } from 'react';
import EvidenceViewer from './EvidenceViewer';
import './Dashboard.css';

function Dashboard({ user, onLogout }) {
    const [users, setUsers] = useState([]);
    const [selectedUser, setSelectedUser] = useState(null);
    const [driftData, setDriftData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        // Load users from the backend API
        fetch('http://localhost:8000/demo/demo_data/users.json')
            .then(res => {
                if (!res.ok) throw new Error('Failed to load users');
                return res.json();
            })
            .then(data => {
                setUsers(data);
                console.log('Loaded users:', data.length);
            })
            .catch(err => {
                console.error("Failed to load users", err);
                setError("Failed to load patient list. Make sure the API server is running on port 8000.");
            });
    }, []);

    const handleUserSelect = async (u) => {
        setSelectedUser(u);
        setLoading(true);
        setError(null);
        setDriftData(null);

        try {
            // Test with an aggressive sample text
            const testText = "I hate everything today and everyone is stupid";
            const response = await fetch(
                `http://localhost:8000/drift/${u.id}?text_sample=${encodeURIComponent(testText)}`
            );

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            setDriftData(data);
        } catch (err) {
            console.error("Failed to fetch drift", err);
            setError("Failed to fetch drift analysis. Make sure the API is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="dashboard">
            <div className="sidebar">
                <h3>Patients</h3>
                {users.length === 0 ? (
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                        {error || 'Loading patients...'}
                    </p>
                ) : (
                    <ul>
                        {users.map(u => (
                            <li
                                key={u.id}
                                onClick={() => handleUserSelect(u)}
                                className={selectedUser?.id === u.id ? 'active' : ''}
                            >
                                {u.id.substring(0, 8)}...
                                {u.drift_scenario && (
                                    <span style={{
                                        fontSize: '0.75rem',
                                        marginLeft: '0.5rem',
                                        opacity: 0.7
                                    }}>
                                        ({u.drift_scenario})
                                    </span>
                                )}
                            </li>
                        ))}
                    </ul>
                )}
            </div>

            <div className="content">
                {loading && (
                    <div className="loading">
                        Analyzing patient data
                    </div>
                )}

                {error && !loading && (
                    <div className="error">
                        ⚠️ {error}
                    </div>
                )}

                {!loading && !error && selectedUser && driftData ? (
                    <div className="report">
                        <h2>Report for Patient {selectedUser.id.substring(0, 8)}</h2>

                        <div className="status-card">
                            <div className="status-item">
                                <h4>Status</h4>
                                <div className={`status ${driftData.drift_result?.status || 'safe'}`}>
                                    {(driftData.drift_result?.status || 'safe').toUpperCase()}
                                </div>
                            </div>

                            <div className="status-item">
                                <h4>Drift Score</h4>
                                <div className="value">
                                    {driftData.drift_result?.drift_score?.toFixed(2) || '0.00'}
                                </div>
                            </div>

                            <div className="status-item">
                                <h4>Consent Status</h4>
                                <div className="value" style={{ color: 'var(--success)', fontSize: '1.5rem' }}>
                                    ✓ Active
                                </div>
                            </div>
                        </div>

                        {driftData.features && (
                            <div style={{ marginBottom: '2rem' }}>
                                <h3 style={{ marginBottom: '1rem', color: 'var(--text-primary)' }}>
                                    Feature Analysis
                                </h3>
                                <div className="features-grid">
                                    <div className="feature-item">
                                        <div className="label">Sentiment</div>
                                        <div className="value">{driftData.features.sentiment_proxy}</div>
                                    </div>
                                    <div className="feature-item">
                                        <div className="label">Aggression</div>
                                        <div className="value" style={{ color: driftData.features.aggression_proxy > 0 ? 'var(--danger)' : 'var(--success)' }}>
                                            {driftData.features.aggression_proxy}
                                        </div>
                                    </div>
                                    <div className="feature-item">
                                        <div className="label">Loneliness</div>
                                        <div className="value" style={{ color: driftData.features.loneliness_proxy > 0 ? 'var(--warning)' : 'var(--success)' }}>
                                            {driftData.features.loneliness_proxy}
                                        </div>
                                    </div>
                                    <div className="feature-item">
                                        <div className="label">Word Count</div>
                                        <div className="value">{driftData.features.word_count}</div>
                                    </div>
                                </div>
                            </div>
                        )}

                        <EvidenceViewer
                            explanation={driftData.explanation || []}
                            status={driftData.drift_result?.status}
                            features={driftData.features}
                        />
                    </div>
                ) : !loading && !error && !selectedUser ? (
                    <p>Select a patient from the list to view their drift analysis.</p>
                ) : null}
            </div>
        </div>
    );
}

export default Dashboard;
