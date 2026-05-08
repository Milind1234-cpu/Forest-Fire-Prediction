# Forest Fire Predictive Analytics Dashboard

Complete project documentation and presentation guide for the forest fire AI/ML dashboard.

## Quick Navigation

### For Presentation

- [PROJECT_PRESENTATION.md](PROJECT_PRESENTATION.md) - Complete project report for examiner review
- [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) - Quick overview and key points
- [PRESENTATION_SCRIPT.md](PRESENTATION_SCRIPT.md) - Demo speaking guide
- [QUICK_REFERENCE_CARD.md](QUICK_REFERENCE_CARD.md) - Last-minute review card

### For Development

- [MAIN_FILES_GUIDE.md](MAIN_FILES_GUIDE.md) - Codebase navigation
- [QUICK_START_CHECKLIST.md](QUICK_START_CHECKLIST.md) - Current notebook execution checklist
- `forest-fire-dashboard/backend/notebooks/enhance_colab_notebooks.py` - Enhanced notebook generator
- `forest-fire-dashboard/backend/notebooks/validate_enhanced_notebooks.py` - Notebook structure validator

## Quick Start

### Backend

```bash
cd forest-fire-dashboard/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

On Windows with Python 3.11 installed, you can also run:

```powershell
cd forest-fire-dashboard/backend
.\setup_backend_env.ps1
```

Backend:

- API: http://localhost:8000
- Docs: http://localhost:8000/docs

### Frontend

```bash
cd forest-fire-dashboard/frontend
npm install
npm run dev
```

Frontend:

- Dashboard: http://localhost:5173

## Project Overview

The dashboard contains 8 AI/ML modules:

1. Fire Risk Classification
2. Hotspot Clustering
3. Burn Area Prediction
4. 7-Day Fire Risk Forecasting
5. Image Fire Detection
6. GAN Scenario Generation
7. Policy AI
8. Autonomous Agent Monitoring

Tech stack: Python, FastAPI, SQLite, React, TailwindCSS, scikit-learn, XGBoost, TensorFlow/Keras.

Recommended Python for local ML training: Python 3.10 or 3.11. The current backend requirements pin TensorFlow 2.14, which is not ideal for Python 3.12.

## Enhanced Colab/Jupyter Notebooks

The main presentation notebooks have already been upgraded:

- `forest-fire-dashboard/backend/notebooks/01_classification_training.ipynb`
- `forest-fire-dashboard/backend/notebooks/03_mlp_training.ipynb`
- `forest-fire-dashboard/backend/notebooks/04_lstm_training.ipynb`

They now include:

- Colab setup cells with dependency installation guidance
- `FAST_MODE` for quick smoke tests
- Data quality checks and descriptive statistics
- Feature engineering sections with formulas
- Professional visualizations
- Model comparisons and residual/error analysis
- Dashboard-compatible artifact export cells

Regenerate the enhanced notebooks at any time:

```bash
python forest-fire-dashboard/backend/notebooks/enhance_colab_notebooks.py
```

Validate the notebook structure without training models:

```bash
python forest-fire-dashboard/backend/notebooks/validate_enhanced_notebooks.py
```

## Project Structure

```text
forest-fire-dashboard/
|-- backend/
|   |-- app.py
|   |-- routes/
|   |-- services/
|   |-- models/
|   |-- data/
|   |-- notebooks/
|   `-- scripts/
|-- frontend/
|   |-- src/
|   |-- package.json
|   `-- vite.config.js
`-- database/
    `-- forest_fire.db
```

## Demo Flow

Recommended 15-minute flow:

1. Overview dashboard
2. Fire risk classification
3. Hotspot clustering map
4. Image fire detection
5. 7-day forecast
6. Quick tour of remaining modules
7. Enhanced notebooks and model training process

## Key Results

| Module | Metric | Result |
|---|---:|---:|
| Classification | Accuracy | 98%+ |
| Image Detection | Accuracy | 98%+ |
| Burn Area | MAE | ~12 ha |
| Forecasting | Directional accuracy | ~85% |
| Clustering | Silhouette score | ~0.71 |

## Pre-Presentation Checklist

- [ ] Backend starts at http://localhost:8000
- [ ] Frontend starts at http://localhost:5173
- [ ] All 8 dashboard modules open successfully
- [ ] Enhanced notebooks pass validation
- [ ] Notebooks have been run in Jupyter/Colab and saved with outputs
- [ ] Demo script has been practiced
- [ ] Key metrics and limitations are understood

## Troubleshooting

Backend dependencies:

```bash
cd forest-fire-dashboard/backend
pip install -r requirements.txt
```

Frontend dependencies:

```bash
cd forest-fire-dashboard/frontend
npm install
```

Model regeneration:

```bash
cd forest-fire-dashboard/backend
python scripts/retrain_models.py
```

Notebook regeneration:

```bash
python forest-fire-dashboard/backend/notebooks/enhance_colab_notebooks.py
```
