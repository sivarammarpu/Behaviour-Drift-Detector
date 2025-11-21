# 🧠 Behaviour Drift Detector

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.121.3-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2.0-61DAFB.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An ethical, auditable AI system that detects personality shifts in consenting users over time and surfaces interpretable signals with human-review workflows.

![Behaviour Drift Detector Dashboard](https://via.placeholder.com/800x400/1e293b/6366f1?text=Behaviour+Drift+Detector)

## 🌟 Features

### 🎯 Core Capabilities
- **Temporal Drift Detection**: Identifies personality shifts over weeks/months using time-series analysis
- **Multi-dimensional Analysis**: Tracks aggression, loneliness, confidence, and sentiment volatility
- **Explainable AI**: Provides interpretable evidence and feature deltas for every detection
- **Human-in-the-Loop**: Critical alerts require therapist/HR review before action

### 🔒 Privacy & Ethics First
- **Consent-Required Processing**: No data processing without explicit user consent
- **PII Anonymization**: Automatic scrubbing of emails, phone numbers, and sensitive data
- **Minimal Retention**: Raw text deleted after processing unless explicitly consented
- **Audit Trail**: Tamper-evident logging of all model decisions and human overrides
- **GDPR/HIPAA Considerations**: Built-in data subject rights (export, delete, correct)

### 💻 Modern Tech Stack
- **Backend**: FastAPI with async support, Pydantic validation, and OpenAPI docs
- **Frontend**: React 18 with modern hooks, responsive design, and dark theme
- **ML Pipeline**: Sentence embeddings, Z-score drift detection, and baseline modeling
- **Data**: Synthetic data generator with controlled drift scenarios

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 14+
- npm or yarn

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/sivarammarpu/Behaviour-Drift-Detector.git
cd Behaviour-Drift-Detector
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Generate synthetic data**
```bash
python src/data/synthetic_generator.py --n_users 10 --weeks 12
```

4. **Train baseline models**
```bash
python -m src.models.baseline.trainer
```

5. **Start the API server**
```bash
python -m uvicorn api.server.app:app --reload --port 8000
```

6. **Install and start the React dashboard** (in a new terminal)
```bash
cd web-dashboard
npm install
npm start
```

7. **Access the application**
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## 📊 Architecture

```
┌─────────────────┐
│   User Devices  │
│  (Mobile/Web)   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│         Ingestion & Consent Guard       │
│  (Validates consent, rate limiting)     │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│       Feature Extraction Layer          │
│  • NLP features (sentiment, toxicity)   │
│  • Embeddings (sentence-transformers)   │
│  • Activity metrics (frequency, timing) │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│      Temporal Drift Detection           │
│  • User-specific baseline models        │
│  • Z-score anomaly detection            │
│  • Multi-dimensional drift scoring      │
└────────┬────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│    Explainability & Human Review        │
│  • Evidence viewer with snippets        │
│  • Feature importance visualization     │
│  • Therapist/HR approval workflow       │
└─────────────────────────────────────────┘
```

## 📁 Project Structure

```
Behaviour-Drift-Detector/
├── api/
│   └── server/
│       ├── app.py                 # FastAPI application
│       ├── routes/                # API endpoints
│       │   ├── ingest.py         # Data ingestion
│       │   ├── drift.py          # Drift detection
│       │   └── consent.py        # Consent management
│       └── middleware/
│           └── consent_guard.py  # Consent validation
├── src/
│   ├── data/
│   │   ├── schema.yaml           # Data models
│   │   ├── synthetic_generator.py # Demo data generator
│   │   └── anonymizer.py         # PII scrubbing
│   ├── features/
│   │   ├── text_features.py      # NLP feature extraction
│   │   └── activity_features.py  # Behavioral metrics
│   └── models/
│       ├── baseline/
│       │   ├── embedding_model.py
│       │   └── trainer.py        # Baseline training
│       └── temporal_transformer.py # Drift detector
├── web-dashboard/
│   ├── src/
│   │   ├── App.jsx               # Main React app
│   │   ├── components/
│   │   │   ├── Dashboard.jsx     # Patient dashboard
│   │   │   └── EvidenceViewer.jsx # Evidence display
│   │   └── index.css             # Modern dark theme
│   └── package.json
├── demo/
│   ├── demo_data/                # Synthetic user data
│   └── demo_run.py               # End-to-end demo script
├── docs/
│   ├── roadmap.md                # 12-week development plan
│   └── consent_templates/        # Consent form templates
├── README.md
├── PRIVACY.md                    # Privacy policy
├── ETHICS.md                     # Ethical guidelines
├── SECURITY.md                   # Security practices
└── requirements.txt
```

## 🎨 User Interface

### Login Page
Clean, modern design with gradient background and simple authentication flow.

### Dashboard
- **Patient List**: Sidebar with all consenting users
- **Status Cards**: Real-time drift status (Safe/Warning/Critical)
- **Feature Analysis**: Sentiment, aggression, loneliness metrics
- **Evidence Viewer**: Interpretable explanations with action buttons

### Color Scheme
- Primary: Indigo (#6366f1)
- Secondary: Purple (#8b5cf6)
- Success: Green (#10b981)
- Warning: Amber (#f59e0b)
- Danger: Red (#ef4444)
- Background: Dark slate (#0f172a, #1e293b)

## 🔌 API Endpoints

### `POST /ingest/`
Ingest new user messages with consent validation.

**Request:**
```json
{
  "user_id": "user-123",
  "content": "I'm feeling great today!",
  "source": "text",
  "timestamp": "2025-01-15T10:30:00Z"
}
```

**Response:**
```json
{
  "status": "ingested",
  "id": "msg-456"
}
```

### `GET /drift/{user_id}`
Detect personality drift for a specific user.

**Parameters:**
- `user_id`: User identifier
- `text_sample` (optional): Text to analyze

**Response:**
```json
{
  "drift_result": {
    "status": "warning",
    "drift_score": 2.3,
    "details": "Z-score: 2.30"
  },
  "features": {
    "sentiment_proxy": -1,
    "aggression_proxy": 2,
    "loneliness_proxy": 0,
    "word_count": 8
  },
  "explanation": [
    "Detected aggressive keywords",
    "High sentiment volatility"
  ]
}
```

### `POST /consent/`
Update user consent status.

**Request:**
```json
{
  "user_id": "user-123",
  "consented": false
}
```

## 🧪 Testing

### Run Demo Script
```bash
python demo/demo_run.py
```

This will:
1. Generate synthetic data (5 users, 8 weeks)
2. Train baseline models
3. Start the API server
4. Ingest a test message
5. Detect drift and display results

### Manual Testing
1. Open http://localhost:8000/docs
2. Try the `/drift/{user_id}` endpoint with a user ID from `demo/demo_data/users.json`
3. Add a `text_sample` parameter to test drift detection

## 📈 Roadmap

### Phase 1: MVP (Weeks 1-4) ✅
- [x] Project skeleton and documentation
- [x] Synthetic data generator
- [x] Feature extraction (text-based)
- [x] Baseline model and drift detector
- [x] FastAPI server with core endpoints
- [x] React dashboard with modern UI

### Phase 2: Pilot & Refinement (Weeks 5-8)
- [ ] Privacy hardening (encryption, differential privacy)
- [ ] Pilot deployment with consenting users
- [ ] Model iteration based on feedback
- [ ] Dashboard enhancements (charts, trends)

### Phase 3: Production & Compliance (Weeks 9-12)
- [ ] Infrastructure productionization (k8s, scaling)
- [ ] Compliance audits (GDPR, HIPAA)
- [ ] Security hardening and penetration testing
- [ ] Final release and documentation

## 🛡️ Security & Privacy

### Data Protection
- **Encryption**: All data encrypted at rest and in transit (TLS)
- **Pseudonymization**: User IDs hashed with salt
- **Access Control**: Role-based access control (RBAC)
- **Secrets Management**: Environment variables for sensitive data

### Compliance
- **GDPR**: Data subject rights (access, delete, correct)
- **HIPAA**: PHI handling considerations documented
- **Audit Logs**: Immutable logs for all decisions

### Ethical Safeguards
- **Beneficence**: Designed to help, not punish
- **Non-maleficence**: False positive mitigation
- **Autonomy**: User control over data
- **Justice**: Fairness and bias mitigation

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting PRs.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Sivarammarpu**
- GitHub: [@sivarammarpu](https://github.com/sivarammarpu)

## 🙏 Acknowledgments

- Built with guidance from ethical AI principles
- Inspired by mental health and workplace wellness initiatives
- Thanks to the open-source community for amazing tools

## 📞 Support

For questions or support, please open an issue on GitHub or contact the maintainer.

---

**⚠️ Disclaimer**: This is a research/demo project. For production use in healthcare or HR contexts, please ensure compliance with local regulations and conduct thorough security audits.
