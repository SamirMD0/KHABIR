# 🚗 Accident Analysis and Detection System

A comprehensive web application for analyzing vehicle accident images and videos using computer vision, AI, and semantic search. The system automatically detects vehicles, identifies damage patterns, and uses historical case similarity to assist in accident analysis.

---

## 📋 Project Overview

This is a full-stack application designed to:
- **Detect and analyze vehicle accidents** from uploaded images/videos
- **Identify vehicle types, colors, and damage patterns** using YOLOv8 and Roboflow
- **Find similar historical accident cases** using FAISS semantic search
- **Generate simulation videos** of accidents for visualization
- **Provide AI-powered chatbot assistance** using Ollama/Llama3
- **Support multi-user workflows** with role-based access (admin, witness, expert)
- **Store and retrieve analysis results** with SQLite database

---

## ✨ Key Features

### 1. **Computer Vision & Object Detection**
   - YOLOv8 model for vehicle detection
   - Roboflow API integration for damage classification
   - Color detection and vehicle type identification
   - Bounding box visualization and annotation

### 2. **Semantic Search & Similarity Matching**
   - FAISS index for fast similarity search across historical cases
   - Sentence Transformer embeddings for accident analysis context
   - Quick retrieval of similar past accidents

### 3. **AI-Powered Analysis**
   - Ollama/Llama3 chatbot for accident case discussions
   - Context-aware responses based on case analysis
   - Natural language processing for investigation support

### 4. **Video Generation**
   - Simulation video generation from accident data
   - Frame-by-frame annotation with detection results
   - Video composition and rendering with OpenCV

### 5. **User Management**
   - Authentication system (signup/login)
   - Role-based access (admin, witness, expert)
   - User-specific case management and dashboards

### 6. **Database Management**
   - SQLAlchemy ORM with SQLite backend
   - Alembic migrations for schema versioning
   - Case history tracking and metadata storage

---

## 🛠️ Technology Stack

### **Backend**
- **Framework**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM & Alembic migrations
- **Authentication**: Flask-Login with password hashing
- **CORS**: Flask-CORS for cross-origin requests
- **File Upload**: Werkzeug with secure file handling

### **Computer Vision & ML**
- **Object Detection**: YOLOv8 (nano & small models)
- **Integration**: Roboflow API for custom damage detection
- **Color Detection**: webcolors library
- **Image Processing**: OpenCV (cv2), PIL/Pillow
- **Clustering**: scikit-learn KMeans

### **Semantic Search**
- **Vector Database**: FAISS (Facebook AI Similarity Search)
- **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)
- **Serialization**: Pickle for index persistence

### **AI & NLP**
- **LLM**: Ollama with Llama3 model
- **Geometry**: Shapely for spatial analysis
- **Numerical**: NumPy for array operations

### **Frontend** (Mobile & Web)
- **Web Templates**: Jinja2 templates with HTML/CSS/JavaScript
- **Mobile App**: Separate mobile-app directory (Flutter/React Native)
- **Styling**: Custom CSS for dashboards and result pages

### **DevOps & Tools**
- **Hot Reload**: LiveReload for development
- **Environment**: python-dotenv for configuration
- **HTTP**: Requests library for API calls

---

## 📁 Project Structure

```
Car3/
├── backend/                          # Main Flask application
│   ├── app.py                       # Flask app factory & configuration
│   ├── init_db.py                   # Database initialization
│   ├── database/
│   │   ├── models.py               # SQLAlchemy data models (AccidentCase, User)
│   │   └── operations.py           # Database CRUD operations
│   ├── routes/                     # API endpoints
│   │   ├── auth.py                # User signup/login
│   │   ├── analyze.py             # Core analysis engine (detection, classification)
│   │   ├── accident_similarity_faiss.py  # FAISS similarity search
│   │   ├── chat.py                # Ollama chatbot integration
│   │   ├── dashboard.py           # User dashboard
│   │   ├── upload.py              # File upload handling
│   │   ├── generate_video.py      # Video generation
│   │   ├── generate_simulation_video.py  # Simulation rendering
│   │   ├── poll.py                # Analysis status polling
│   │   └── result.py              # Result retrieval
│   ├── utils/
│   │   ├── detector.py            # YOLOv8 detection wrapper
│   │   ├── chatbot.py             # Chatbot logic
│   │   ├── video_generator.py     # Video rendering utilities
│   │   ├── summary_index.py       # FAISS index management
│   │   ├── accident_similarity_faiss.py  # Similarity utilities
│   │   └── seed_historical_cases.py     # Sample data seeder
│   ├── static/
│   │   ├── css/                   # Stylesheets
│   │   ├── js/                    # Client-side scripts
│   │   ├── img/                   # Images & icons
│   │   ├── CropImg/              # Cropped detection results
│   │   ├── results/              # Analysis result images
│   │   └── videos/               # Generated videos
│   ├── templates/                # HTML pages
│   │   ├── index.html            # Upload page
│   │   ├── analyze.html          # Analysis view
│   │   ├── result.html           # Results display
│   │   ├── dashboard.html        # User dashboard
│   │   └── ...
│   ├── data/
│   │   ├── accident_summaries.csv     # Historical case data
│   │   └── summary_index.faiss       # Pre-built FAISS index
│   └── requirements.txt          # Python dependencies
│
├── database/
│   ├── accident.db               # SQLite database (git-ignored)
│   └── accident.sqbpro           # DB Browser project file
│
├── faiss/
│   ├── accident_index.index      # FAISS similarity index (git-ignored)
│   └── accident_mapping.pkl      # Case ID mappings (git-ignored)
│
├── migrations/                    # Alembic database migrations
│   ├── alembic.ini
│   ├── env.py
│   └── versions/                 # Migration history
│
├── models/
│   ├── yolov8n.pt               # YOLOv8 nano model (git-ignored)
│   └── yolov8s.pt               # YOLOv8 small model (git-ignored)
│
├── mobile-app/                   # Separate mobile application
├── instance/                     # Flask instance folder
├── venv/                        # Python virtual environment (git-ignored)
├── .env                         # Environment variables (git-ignored)
├── .env.example                 # Template for environment setup
├── .gitignore                   # Git exclusion rules
└── README.md                    # This file
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- Ollama (for LLM chat features)
- Git

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/Car3.git
cd Car3

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Configure Environment
```bash
# Copy template and fill in your keys
cp .env.example .env

# Generate a secure SECRET_KEY for production:
python -c "import secrets; print(secrets.token_hex(32))"

# Edit .env with your values:
# FLASK_ENV=development
# SECRET_KEY=your_generated_key_here
# ROBOFLOW_API_KEY=your_api_key_here
```

### 3. Initialize Database
```bash
cd backend
python init_db.py
```

### 4. Start Services
```bash
# Terminal 1: Start Ollama (for chat features)
ollama serve

# Terminal 2: Start Flask app
flask run
```

Visit: `http://localhost:5000`

---

## 🔐 Security

This project has been hardened with **server-side authentication** and **session security**. 

⚠️ **Read [SECURITY.md](SECURITY.md) before deploying to production.**

Key security features:
- ✅ Server-side Flask sessions (not localStorage)
- ✅ Password hashing with bcrypt
- ✅ Admin authorization validated on server
- ✅ HTTP-only secure cookies
- ✅ CSRF protection
- ✅ All routes protected with auth decorators

---

## 💡 Main Workflows

### **Image Analysis Workflow**
1. User uploads accident image
2. System detects vehicles using YOLOv8
3. Roboflow classifies damage types
4. FAISS searches for similar historical cases
5. Results displayed with annotations and chat

### **Video Generation Workflow**
1. Analyze multiple frames from video
2. Track vehicle positions across frames
3. Render simulation video with annotations
4. Store generated video for review

### **Case Similarity Workflow**
1. Generate semantic embeddings from case analysis
2. FAISS indexes embeddings for fast search
3. Query returns top-K similar historical cases
4. Support investigation with precedents

---

## 📊 Data Models

### **AccidentCase**
```python
- id: Primary key
- user_id: Owner of the case
- image_path: Uploaded image location
- image_hash: For duplicate detection
- status: pending, analyzing, complete
- vehicle_type, vehicle_color: Detected attributes
- damage_location, damage_details: Classification
- witness_observation, expert_notes: User inputs
- embedding: Semantic vector for similarity search
- created_at, analyzed_at: Timestamps
```

### **User**
```python
- id: Primary key
- username: Unique identifier
- password_hash: Encrypted password
- is_admin: Role flag
- cases: Relationship to AccidentCases
```

---

## 🔑 Key Technologies Explained

| Technology | Purpose | Why Used |
|-----------|---------|----------|
| **YOLOv8** | Real-time object detection | Fast, accurate vehicle/damage detection |
| **Roboflow** | Custom damage classification | Specialized accident damage models |
| **FAISS** | Vector similarity search | Ultra-fast indexing of thousands of cases |
| **Ollama/Llama3** | Open-source LLM | Privacy-friendly, runs locally |
| **SQLAlchemy** | Database ORM | Type-safe, migration support |
| **OpenCV** | Video/image processing | Robust frame manipulation and rendering |
| **Sentence Transformers** | Text embeddings | Generate semantic vectors from case text |

---

## 🔐 Security Notes

- **API Keys**: Never commit `.env` file (use `.env.example`)
- **Database**: SQLite suitable for development; use PostgreSQL for production
- **Authentication**: Implement JWT tokens and HTTPS in production
- **File Upload**: Validate file types and sanitize filenames

---

## 📈 Future Enhancements

- [ ] PostgreSQL support for production scaling
- [ ] JWT token authentication
- [ ] Advanced filtering and reporting dashboard
- [ ] Batch processing for multiple cases
- [ ] Mobile app deployment (iOS/Android)
- [ ] Real-time collaborative analysis
- [ ] Case export (PDF reports)
- [ ] Custom model training pipeline

---

## 📝 License

[Add your license here]

---

## 👥 Contributing

[Add contribution guidelines]

---

## 📧 Support

For issues or questions, please open a GitHub issue or contact the development team.
