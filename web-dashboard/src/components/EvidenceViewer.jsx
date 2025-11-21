import React, { useState } from 'react';
import './EvidenceViewer.css';

function EvidenceViewer({ explanation, status, features }) {
    const [actionTaken, setActionTaken] = useState(null);

    const handleApprove = () => {
        setActionTaken('approved');
        console.log('Alert confirmed by therapist');
        // In real app: POST to /api/alerts/confirm
    };

    const handleDismiss = () => {
        setActionTaken('dismissed');
        console.log('Alert dismissed as false positive');
        // In real app: POST to /api/alerts/dismiss
    };

    return (
        <div className="evidence-viewer">
            <h3>Evidence & Explanation</h3>

            {explanation && explanation.length > 0 ? (
                <ul>
                    {explanation.map((item, idx) => (
                        <li key={idx}>{item}</li>
                    ))}
                </ul>
            ) : (
                <p style={{ color: 'var(--text-secondary)', fontStyle: 'italic' }}>
                    No significant behavioral changes detected. Patient appears stable.
                </p>
            )}

            {features && (
                <div className="features-grid">
                    <div className="feature-item">
                        <div className="label">Character Count</div>
                        <div className="value">{features.char_count}</div>
                    </div>
                    <div className="feature-item">
                        <div className="label">Avg Word Length</div>
                        <div className="value">{features.avg_word_length?.toFixed(1)}</div>
                    </div>
                </div>
            )}

            {status && status !== 'safe' && !actionTaken && (
                <div className="actions">
                    <button className="btn-approve" onClick={handleApprove}>
                        Confirm Alert
                    </button>
                    <button className="btn-dismiss" onClick={handleDismiss}>
                        Dismiss as False Positive
                    </button>
                </div>
            )}

            {actionTaken && (
                <div style={{
                    marginTop: '1rem',
                    padding: '1rem',
                    background: actionTaken === 'approved' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(148, 163, 184, 0.1)',
                    borderRadius: '8px',
                    color: actionTaken === 'approved' ? 'var(--success)' : 'var(--text-secondary)',
                    fontWeight: 600
                }}>
                    {actionTaken === 'approved' ? '✓ Alert confirmed and logged' : '✓ Alert dismissed'}
                </div>
            )}
        </div>
    );
}

export default EvidenceViewer;
