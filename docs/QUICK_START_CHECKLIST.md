# Quick Start Checklist

Use this checklist to run and verify the enhanced notebook workflow before a presentation or review.

## 1. Environment

- [ ] Python environment is active
- [ ] Python version is 3.10 or 3.11 for local ML training
- [ ] Backend dependencies are installed

```bash
cd forest-fire-dashboard/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Optional Windows helper:

```powershell
cd forest-fire-dashboard/backend
.\setup_backend_env.ps1
```

- [ ] Frontend dependencies are installed

```bash
cd forest-fire-dashboard/frontend
npm install
```

## 2. Regenerate Enhanced Notebooks

The notebooks are already enhanced, but this command rebuilds them from the source generator if needed.

```bash
python forest-fire-dashboard/backend/notebooks/enhance_colab_notebooks.py
```

Expected files:

- [ ] `forest-fire-dashboard/backend/notebooks/01_classification_training.ipynb`
- [ ] `forest-fire-dashboard/backend/notebooks/03_mlp_training.ipynb`
- [ ] `forest-fire-dashboard/backend/notebooks/04_lstm_training.ipynb`

## 3. Validate Notebook Structure

Run the lightweight validator before opening notebooks.

```bash
python forest-fire-dashboard/backend/notebooks/validate_enhanced_notebooks.py
```

Expected result:

- [ ] All three notebooks pass JSON validation
- [ ] All code cells parse as Python
- [ ] Required enhancement sections are present

## 4. Notebook Runtime Mode

Each enhanced notebook now has a setup cell with:

```python
FAST_MODE = False
```

Use:

- [ ] `FAST_MODE = True` for quick smoke tests
- [ ] `FAST_MODE = False` for final presentation-quality runs

## 5. Run Notebooks End to End

Open each notebook in Jupyter or Google Colab, then run all cells.

### Classification Notebook

- [ ] Open `01_classification_training.ipynb`
- [ ] Run all cells
- [ ] Confirm feature engineering output appears
- [ ] Confirm GridSearchCV results appear
- [ ] Confirm model comparison chart appears
- [ ] Confirm confusion matrices appear
- [ ] Confirm dashboard-compatible classifier artifacts save

### MLP Notebook

- [ ] Open `03_mlp_training.ipynb`
- [ ] Run all cells
- [ ] Confirm engineered feature analysis appears
- [ ] Confirm architecture/learning-rate tuning appears
- [ ] Confirm training history plots appear
- [ ] Confirm prediction-vs-actual and residual plots appear
- [ ] Confirm enhanced and dashboard-compatible artifacts save

### LSTM Notebook

- [ ] Open `04_lstm_training.ipynb`
- [ ] Run all cells
- [ ] Confirm 10-feature time-series analysis appears
- [ ] Confirm attention model summary appears
- [ ] Confirm training history plots appear
- [ ] Confirm forecast-vs-actual chart appears
- [ ] Confirm attention weights visualization appears
- [ ] Confirm enhanced and dashboard-compatible artifacts save

## 6. Run the Dashboard

Backend:

```bash
cd forest-fire-dashboard/backend
python app.py
```

Frontend:

```bash
cd forest-fire-dashboard/frontend
npm run dev
```

Checks:

- [ ] Backend opens at http://localhost:8000/docs
- [ ] Frontend opens at http://localhost:5173
- [ ] Classification page works
- [ ] Prediction page works
- [ ] Forecast page works
- [ ] Image detection page works
- [ ] Clustering page works
- [ ] Policy AI page works
- [ ] Agent monitor page works

## 7. Presentation Readiness

- [ ] Read [PROJECT_PRESENTATION.md](PROJECT_PRESENTATION.md)
- [ ] Practice with [PRESENTATION_SCRIPT.md](PRESENTATION_SCRIPT.md)
- [ ] Review [QUICK_REFERENCE_CARD.md](QUICK_REFERENCE_CARD.md)
- [ ] Prepare to explain the enhanced notebooks
- [ ] Know the difference between research artifacts and dashboard-compatible artifacts
- [ ] Mention `FAST_MODE` only as a development convenience, not as final training

## Success Criteria

You are ready when:

- [ ] The validator passes
- [ ] All three enhanced notebooks run and are saved with outputs
- [ ] The dashboard runs locally
- [ ] You can explain the major visualizations and metrics
- [ ] You can answer why the notebooks preserve dashboard-compatible exports
