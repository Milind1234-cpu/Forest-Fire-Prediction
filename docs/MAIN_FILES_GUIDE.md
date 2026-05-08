# 🔥 Forest Fire Dashboard - Main Files Guide

## 📚 Quick Navigation

### 🎯 **Want to understand clustering?**
→ Start with `backend/notebooks/02_clustering_training.ipynb`

### 🎯 **Want to modify clustering logic?**
→ Edit `backend/services/clustering_service.py`

### 🎯 **Want to change the map display?**
→ Edit `frontend/src/components/LeafletMap.jsx`

### 🎯 **Want to modify the clustering UI?**
→ Edit `frontend/src/pages/Clustering.jsx`

---

## 📓 Jupyter Notebooks (Learning & Training)

These notebooks show you HOW the ML models work and are trained.

### ⭐ **`backend/notebooks/02_clustering_training.ipynb`**
**Purpose**: Train K-Means, DBSCAN, and Hierarchical clustering models

**What you'll learn**:
- How to load NASA FIRMS satellite fire data
- Feature scaling (StandardScaler)
- K-Means clustering with k=5
- DBSCAN density-based clustering
- Hierarchical agglomerative clustering
- How to save trained models as .pkl files

**Key code sections**:
```python
# Load data
df = pd.read_csv('../data/nasa_firms.csv')
features = df[['latitude', 'longitude', 'brightness']].values

# Scale features
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features)

# K-Means
kmeans = KMeans(n_clusters=5, random_state=42)
labels = kmeans.fit_predict(features_scaled)

# DBSCAN
dbscan = DBSCAN(eps=0.5, min_samples=5)
labels = dbscan.fit_predict(features_scaled)

# Hierarchical
hierarchical = AgglomerativeClustering(n_clusters=5, linkage='ward')
labels = hierarchical.fit_predict(features_scaled)
```

---

### **`backend/notebooks/01_classification_training.ipynb`**
**Purpose**: Train fire risk classification models (RF, XGBoost, SVM, LR)

**What you'll learn**:
- Binary classification (fire vs no-fire)
- Feature importance analysis
- Model comparison (accuracy, precision, recall)
- Confusion matrix visualization

---

### **`backend/notebooks/03_mlp_training.ipynb`**
**Purpose**: Train MLP neural network for burn area prediction

**What you'll learn**:
- Regression with neural networks
- Multi-layer perceptron architecture
- Feature normalization
- MAE (Mean Absolute Error) evaluation

---

### **`backend/notebooks/04_lstm_training.ipynb`**
**Purpose**: Train LSTM for 7-day fire risk forecasting

**What you'll learn**:
- Time series forecasting
- Bidirectional LSTM architecture
- Sequence preparation
- Seasonal trend analysis

---

### **`backend/notebooks/05_cnn_training.ipynb`**
**Purpose**: Train CNN for fire/smoke image detection

**What you'll learn**:
- Image classification with CNNs
- Data augmentation
- Transfer learning
- Validation accuracy optimization

---

## 🔧 Backend Files (API & Business Logic)

### ⭐ **`backend/services/clustering_service.py`**
**Purpose**: Core clustering implementation

**Key functions**:

```python
def cluster(coordinates, algorithm, n_clusters):
    """
    Main clustering function
    
    Args:
        coordinates: List of {lat, lon, brightness} dicts
        algorithm: 'kmeans', 'dbscan', or 'hierarchical'
        n_clusters: Number of clusters (for kmeans/hierarchical)
    
    Returns:
        {
            clusters: [...],
            statistics: {...},
            heatmap_data: [[...]],
            timestamp: "..."
        }
    """
```

**What it does**:
1. Validates and filters coordinates
2. Scales features using StandardScaler
3. Runs selected clustering algorithm
4. Calculates cluster centers
5. Assigns risk levels based on brightness and size
6. Generates heatmap grid
7. Saves clusters to database
8. Returns results

**Risk level logic** (IMPORTANT):
```python
if avg_brightness >= 450 or point_count >= 30:
    risk_level = "Extreme"
elif avg_brightness >= 400 or point_count >= 25:
    risk_level = "High"
elif avg_brightness >= 350 or point_count >= 20:
    risk_level = "Moderate"
elif avg_brightness >= 320:
    risk_level = "Low"
else:
    risk_level = "No Risk"
```

---

### **`backend/routes/clustering.py`**
**Purpose**: API endpoint for clustering

**Endpoint**: `POST /api/cluster`

**Request body**:
```json
{
  "coordinates": [
    {"lat": 36.5, "lon": -119.5, "brightness": 350},
    ...
  ],
  "algorithm": "kmeans",
  "n_clusters": 5
}
```

**Response**:
```json
{
  "clusters": [
    {
      "cluster_id": 0,
      "center": {"lat": 36.5, "lon": -119.5},
      "points": 25,
      "avg_brightness": 375.2,
      "risk_level": "Moderate"
    },
    ...
  ],
  "statistics": {
    "total_hotspots": 75,
    "high_risk_zones": 2,
    "moderate_risk_zones": 1
  },
  "heatmap_data": [[0.5, 0.3, ...], ...],
  "timestamp": "2026-04-23T10:30:00Z"
}
```

---

### **`backend/app.py`**
**Purpose**: FastAPI application entry point

**Key sections**:
- CORS middleware configuration
- Router registration
- Startup event (database init, model loading)
- Global exception handler

**How to run**:
```bash
cd forest-fire-dashboard/backend
python app.py
```

---

### **`backend/config.py`**
**Purpose**: Application settings

**Key settings**:
```python
class Settings(BaseSettings):
    host: str = "127.0.0.1"
    port: int = 8000
    
    # Fire risk thresholds
    threshold_temperature: float = 30.0  # °C
    threshold_humidity: float = 30.0     # %
    threshold_wind_speed: float = 15.0   # m/s
    threshold_fwi: float = 25.0          # Fire Weather Index
    
    # FWI risk boundaries
    fwi_low: float = 5.0
    fwi_moderate: float = 15.0
    fwi_high: float = 25.0
    fwi_extreme: float = 40.0
```

---

### **`backend/database.py`**
**Purpose**: SQLite database schema and connection

**Tables**:
- `predictions` - Fire risk predictions
- `forecasts` - 7-day forecasts
- `clusters` - Clustering results
- `detections` - Image fire detections
- `scenarios` - GAN-generated scenarios
- `policy_analyses` - Policy document analyses
- `agent_logs` - Agent activity logs

---

## 🎨 Frontend Files (UI & Visualization)

### ⭐ **`frontend/src/pages/Clustering.jsx`**
**Purpose**: Clustering module UI

**Key features**:
- Algorithm selection buttons (K-Means, DBSCAN, Hierarchical)
- Cluster count slider (2-10)
- Statistics cards (total hotspots, high risk zones, moderate risk zones)
- Interactive map with clusters and hotspots
- Cluster list sidebar with click-to-select

**Key state**:
```javascript
const [algorithm, setAlgorithm] = useState('kmeans')
const [nClusters, setNClusters] = useState(5)
const [clusters, setClusters] = useState([])
const [stats, setStats] = useState({})
const [selectedCluster, setSelectedCluster] = useState(null)
```

**Main function**:
```javascript
const runClustering = async (algo, k) => {
  const data = await clusterHotspots({
    coordinates: SAMPLE_COORDS,
    algorithm: algo,
    n_clusters: k
  })
  setClusters(data.clusters)
  setStats(data.statistics)
}
```

---

### ⭐ **`frontend/src/components/LeafletMap.jsx`**
**Purpose**: Interactive map component using Leaflet

**Props**:
```javascript
{
  center: [lat, lon],        // Map center
  zoom: 8,                   // Zoom level
  clusters: [],              // Cluster data
  hotspots: [],              // Hotspot markers
  onClusterClick: (cluster) => {}  // Click handler
}
```

**Key features**:
- Auto-centers map on clusters
- Renders cluster circles with risk-based colors
- Renders hotspot markers
- Interactive popups with cluster details
- Hover effects for better UX
- Risk level legend

**Cluster rendering**:
```javascript
<CircleMarker
  center={[lat, lon]}
  radius={Math.max(12, Math.min(35, points / 2.5))}
  pathOptions={{
    color: getRiskColor(risk_level),
    fillColor: getRiskColor(risk_level),
    fillOpacity: 0.3,
    weight: 3
  }}
  eventHandlers={{
    click: () => onClusterClick(cluster),
    mouseover: (e) => e.target.setStyle({ fillOpacity: 0.6 }),
    mouseout: (e) => e.target.setStyle({ fillOpacity: 0.3 })
  }}
/>
```

**Risk colors**:
```javascript
const RISK_COLORS = {
  'No Risk': '#52B788',   // Green
  'Low': '#A8D8A8',       // Light Green
  'Moderate': '#FF9F1C',  // Orange
  'High': '#FF6B35',      // Fire Orange
  'Extreme': '#E63946'    // Ember Red
}
```

---

### **`frontend/src/utils/api.js`**
**Purpose**: Axios API client

**Key function**:
```javascript
export const clusterHotspots = (data) => 
  apiClient.post('/api/cluster', data).then(r => r.data)
```

**Configuration**:
```javascript
const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 30000
})
```

---

## 🗂️ Data Files

### **`backend/data/nasa_firms.csv`**
**Purpose**: NASA FIRMS satellite fire detection data

**Columns**:
- `latitude` - Fire location latitude
- `longitude` - Fire location longitude
- `brightness` - Fire brightness (Kelvin)
- `scan` - Scan angle
- `track` - Track angle
- `acq_date` - Acquisition date
- `acq_time` - Acquisition time
- `satellite` - Satellite name (Terra/Aqua)
- `confidence` - Detection confidence (0-100)
- `version` - Data version
- `bright_t31` - Brightness temperature band 31
- `frp` - Fire Radiative Power (MW)

**Sample row**:
```csv
latitude,longitude,brightness,scan,track,acq_date,acq_time,satellite,confidence,version,bright_t31,frp
36.5,-119.5,350.2,1.2,1.1,2023-08-15,1430,Terra,85,2.0NRT,310.5,45.3
```

---

## 🔄 Data Flow Diagram

```
User Interface (Clustering.jsx)
    ↓
    [User clicks "Re-run Clustering"]
    ↓
API Call (api.js)
    ↓
    POST /api/cluster
    {
      coordinates: [{lat, lon, brightness}, ...],
      algorithm: "kmeans",
      n_clusters: 5
    }
    ↓
Backend Route (routes/clustering.py)
    ↓
    Validates request with Pydantic
    ↓
Clustering Service (services/clustering_service.py)
    ↓
    1. Validate coordinates
    2. Scale features (StandardScaler)
    3. Run algorithm (K-Means/DBSCAN/Hierarchical)
    4. Calculate cluster centers
    5. Assign risk levels
    6. Generate heatmap
    7. Save to database
    ↓
Response
    {
      clusters: [...],
      statistics: {...},
      heatmap_data: [[...]],
      timestamp: "..."
    }
    ↓
Frontend Update (Clustering.jsx)
    ↓
    setClusters(data.clusters)
    setStats(data.statistics)
    ↓
Map Render (LeafletMap.jsx)
    ↓
    Displays clusters and hotspots on map
```

---

## 🚀 Quick Start Commands

### Run Backend
```bash
cd forest-fire-dashboard/backend
python app.py
```
Backend runs at: http://localhost:8000

### Run Frontend
```bash
cd forest-fire-dashboard/frontend
npm run dev
```
Frontend runs at: http://localhost:5173

### Train Models
```bash
cd forest-fire-dashboard/backend
python scripts/retrain_models.py
```

### Seed Database
```bash
cd forest-fire-dashboard/backend
python scripts/seed_database.py
```

---

## 🐛 Debugging Tips

### Backend Issues
1. Check logs: `backend/logs/error.log`
2. Check console output for errors
3. Test API directly: http://localhost:8000/docs
4. Verify models exist: `backend/models/*.pkl`

### Frontend Issues
1. Open browser console (F12)
2. Check Network tab for API calls
3. Look for console.log messages
4. Verify API is running: http://localhost:8000

### Clustering Not Working
1. Check if coordinates are valid (not NaN)
2. Verify algorithm name is correct ('kmeans', 'dbscan', 'hierarchical')
3. Check if n_clusters is between 2-10
4. Look for errors in backend logs
5. Test with mock data first

---

## 📖 Further Reading

- **Scikit-learn Clustering**: https://scikit-learn.org/stable/modules/clustering.html
- **Leaflet Documentation**: https://leafletjs.com/reference.html
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **React Leaflet**: https://react-leaflet.js.org/
- **NASA FIRMS**: https://firms.modaps.eosdis.nasa.gov/

---

## ✅ What Was Fixed

1. ✅ Coordinate validation (filter NaN/infinity)
2. ✅ Risk level assignment (based on brightness & size)
3. ✅ Sequential cluster IDs (0, 1, 2, ...)
4. ✅ Map auto-centering (focus on clusters)
5. ✅ All hotspots visible (75 instead of 20)
6. ✅ Larger cluster circles (12-35 radius)
7. ✅ Hover effects (visual feedback)
8. ✅ Better popups (improved formatting)
9. ✅ Error handling (console logs & user messages)
10. ✅ Fallback to mock data (when API fails)
