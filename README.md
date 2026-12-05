# CivicResolve 🏙️

**AI-Assisted Multilingual Municipal Grievance Management Platform**

CivicResolve is a web-based municipal grievance management platform designed to connect citizens, municipal administrators, and department officers through a centralized complaint registration and resolution workflow.

The platform uses machine learning, Google Gemini AI, and rule-based validation to analyse civic complaints, recommend departments and priority levels, and identify potentially duplicated reports. Administrators review AI recommendations before assigning complaints to department officers.

It also includes an AI-powered Municipal Help Centre that helps citizens understand municipal rules and government documents through document-based question answering.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [Supported Departments](#-supported-municipal-departments)
- [Supported Languages](#-supported-languages)
- [System Architecture](#%EF%B8%8F-system-architecture)
- [Technology Stack](#%EF%B8%8F-technology-stack)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Environment Variables](#3-configure-environment-variables)
- [Running the Application](#%EF%B8%8F-running-the-application)
- [Application Workflow](#-application-workflow)
- [API Documentation](#-api-documentation)
- [Machine Learning and AI](#-machine-learning-and-ai)
- [Municipal Help Centre](#-municipal-help-centre)
- [Current Limitations](#%EF%B8%8F-current-limitations)
- [Future Enhancements](#-future-enhancements)
- [Testing](#-testing)
- [Contributing](#-contributing)
- [License](#-license)

---

## 📖 Overview

Municipal authorities receive complaints about various public infrastructure and civic issues, including damaged roads, water leakage, blocked drainage, waste accumulation, broken streetlights, fallen trees, and unauthorized encroachments.

Handling these complaints requires several administrative steps:

- Understanding the complaint.
- Identifying the responsible department.
- Determining the priority of the issue.
- Checking for similar existing complaints.
- Reviewing and approving the complaint.
- Assigning it to the appropriate officer.
- Monitoring the work and updating its progress.
- Allowing citizens to verify the resolution.

CivicResolve brings these steps into one platform. Its AI components assist with complaint analysis and recommendations, while the municipal administrator retains control over final verification and assignment.

---

## ❗ Problem Statement

Traditional grievance-management workflows can face several operational challenges:

- Complaints may be assigned to the wrong department.
- Manual complaint classification can increase administrative workload.
- Citizens may submit multiple reports about the same physical issue.
- Different languages and informal descriptions make complaint understanding difficult.
- Administrators may have limited visibility into officer workloads.
- Citizens may not receive clear updates about complaint progress.
- Government rules and municipal regulations can be difficult for citizens to understand.

CivicResolve addresses these problems through multilingual complaint analysis, duplicate detection, administrative verification, workload-based assignment, transparent tracking, and document-based citizen assistance.

---

## ✨ Key Features

### 1. Citizen Complaint Registration
- Submit civic complaints through a web interface.
- Add a description of the reported issue.
- Upload photographic evidence.
- Capture GPS coordinates using browser geolocation.
- Generate a complaint reference for tracking.

### 2. AI-Based Complaint Classification
- Analyses complaint descriptions.
- Recommends one of ten municipal departments.
- Uses machine learning, Gemini semantic analysis, and deterministic rules.
- Identifies the primary issue instead of relying only on individual keywords.
- Flags uncertain or conflicting recommendations for administrator review.

### 3. Multilingual Complaint Understanding
Designed to handle:
- English
- Hindi
- Marathi
- Hinglish
- Roman Hindi
- Roman Marathi
- Mixed Hindi-English
- Mixed Marathi-English

The preprocessing pipeline includes Unicode normalization, spelling normalization, and word- and character-level text features.

### 4. Intelligent Priority Recommendation
Complaints receive one of four recommended priority levels:

| Priority | Description |
| :--- | :--- |
| **Critical** | Immediate attention may be required due to serious risk. |
| **High** | Significant civic issue requiring prompt action. |
| **Medium** | Issue requiring attention within a reasonable period. |
| **Low** | Routine issue that can be handled through normal scheduling. |

Priority recommendations consider factors such as severity, public safety, health risk, and urgency. Administrators can review or modify the suggested priority.

### 5. Duplicate Complaint Detection
- Uses GPS coordinates to identify nearby complaints.
- Calculates geographical distance using the Haversine formula.
- Compares complaint descriptions and categories.
- Uses semantic comparison for selected candidate complaints.
- Identifies likely duplicates and possible duplicates.
- Allows citizens to support an existing complaint.

### 6. Administrator Dashboard
- View submitted complaints.
- Review AI-generated recommendations.
- Verify department and priority.
- Inspect possible duplicate reports.
- Modify AI recommendations.
- Approve or reject complaints.
- Assign complaints to department officers.
- Monitor complaint statistics and officer workloads.

### 7. Officer Management and Workload-Based Assignment
- Department-wise officer directory.
- Filter officers by department.
- Calculate active complaint workload.
- Recommend an officer with the lowest active workload.
- Allow officers to accept assigned complaints.
- Update complaint progress and work remarks.

### 8. Complaint Tracking
- Public complaint tracking using a complaint reference.
- Visual complaint progress timeline.
- Officer remarks and progress updates.
- Before-and-after work photographs.
- Citizen verification of completed work.
- Complaint reopening when the reported issue remains unresolved.

### 9. AI-Powered Municipal Help Centre
- Department-wise municipal information.
- Upload and process official PDF documents.
- Extract document text page by page.
- Retrieve relevant passages for citizen questions.
- Generate plain-language explanations using Gemini.
- Display official document and page references.
- Support English, Hindi, Marathi, and Hinglish.
- Include a pre-complaint diagnostic assistant and evidence checklist.

### 10. Admin Knowledge Base
- Upload municipal and government documents.
- Generate document summaries.
- Inspect extracted document chunks.
- Review and verify uploaded documents.
- Archive documents when they are no longer active.
- Publish only verified documents to citizen-facing views.

---

## 🏢 Supported Municipal Departments

CivicResolve uses a predefined classification system containing ten municipal departments.

| Department ID | Department |
| :---: | :--- |
| **D1** | Road & Transport |
| **D2** | Water Supply |
| **D3** | Drainage & Sewerage |
| **D4** | Waste Management & Sanitation |
| **D5** | Electrical & Street Lighting |
| **D6** | Tree & Environment |
| **D7** | Public Health |
| **D8** | Public Infrastructure |
| **D9** | Encroachment & Enforcement |
| **D10** | General Services |

---

## 🌐 Supported Languages

The complaint-classification system is designed for the following language and script variations:

| Language / Variant | Example |
| :--- | :--- |
| **English** | There is a large pothole on the road. |
| **Hindi** | सड़क पर बहुत बड़ा गड्ढा है। |
| **Marathi** | रस्त्यावर मोठा खड्डा आहे. |
| **Hinglish** | Road pe bada pothole hai. |
| **Roman Marathi** | Rastyavar motha khadda aahe. |
| **Roman Hindi** | Sadak par bada gaddha hai. |
| **Mixed Marathi-English** | रस्त्यावर garbage जमा झाला आहे. |
| **Mixed Hindi-English** | सड़क पर garbage पड़ा हुआ है। |

---

## 🏗️ System Architecture

CivicResolve follows a client-server architecture.

```text
CITIZEN / ADMIN / OFFICER
            |
            v
    REACT 18 FRONTEND
            |
       HTTP / FETCH
            |
            v
  PYTHON FASTAPI BACKEND
            |
   +--------+--------+----------------+
   |                 |                |
   v                 v                v
COMPLAINT API   AI / ML SERVICES   ADMIN & OFFICER
                     |
              +------+------+
              |      |      |
              v      v      v
            TF-IDF GEMINI RULES
              |      |      |
              +------+------+
                     |
                     v
             AI RECOMMENDATION
                     |
   +-----------------+----------------+
   |
   v
ADMIN VERIFICATION
   |
   v
OFFICER ASSIGNMENT
   |
   v
WORK PROGRESS UPDATES
   |
   v
CITIZEN VERIFICATION
```

The Municipal Help Centre uses a separate document-processing and retrieval workflow to answer questions using verified document content.

---

## 🛠️ Technology Stack

### Frontend
- React 18
- JavaScript
- React Router DOM
- Tailwind CSS
- CSS
- Vite
- Native Fetch API

### Backend
- Python 3.11
- FastAPI
- Pydantic
- Uvicorn

### Machine Learning and AI
- Scikit-learn
- TF-IDF Vectorization
- Logistic Regression / Linear SVM, depending on the documented model version
- Google Gemini API
- Rule-based classification and validation
- BM25-based document retrieval

### Document Processing
- `pypdf`
- PDF text extraction
- Semantic document chunking
- Page-level source references

### Current Storage
- In-memory prototype data store
- Base64-encoded image data

---

## 📁 Project Structure

The main repository structure is:

```text
Report.Track.Resolve/
│
├── backend/
│   ├── app/
│   │   ├── data/
│   │   │   └── demo_data.py
│   │   │
│   │   ├── models/
│   │   │
│   │   ├── routers/
│   │   │   ├── admin.py
│   │   │   ├── auth.py
│   │   │   ├── complaints.py
│   │   │   └── officers.py
│   │   │
│   │   ├── schemas/
│   │   │   └── all_schemas.py
│   │   │
│   │   ├── services/
│   │   │   ├── assignment_service.py
│   │   │   ├── classification_policy.py
│   │   │   ├── duplicate_service.py
│   │   │   └── gemini_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── ml/
│   │   ├── data/
│   │   ├── models/
│   │   ├── multilingual_preprocessing.py
│   │   └── train_model.py
│   │
│   ├── requirements.txt
│   └── pyproject.toml
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
│
├── PROJECT_DOCUMENTATION.md
├── test_ai_rules_assistant.py
└── README.md
```

For the complete and latest file structure, refer to `PROJECT_DOCUMENTATION.md`.

---

## 💻 Installation and Setup

### Prerequisites
Install the following before running the project:
- Git
- Node.js 18 or later
- npm
- Python 3.11 or later
- Google Gemini API key

### 1. Clone the Repository
```bash
git clone https://github.com/Rehanpatel3858/Report.Track.Resolve.git
```

Move into the project directory:
```bash
cd Report.Track.Resolve
```

### 2. Backend Setup
Move into the backend directory:
```bash
cd backend
```

Create a Python virtual environment:
```bash
python -m venv venv
```

Activate the virtual environment:

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

Install backend dependencies:
```bash
pip install -r requirements.txt
```

If a dependency is missing, check `requirements.txt` and the backend's `pyproject.toml` before installing it separately.

### 3. Configure Environment Variables
Create a `.env` file inside the `backend/` directory.

Add the following configuration:
```env
GEMINI_API_KEY=your_gemini_api_key
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change_this_password
```

Replace the placeholder API key with your own Google Gemini API key.
Do not commit your `.env` file or expose API credentials in frontend code.

### 4. Frontend Setup
Open a new terminal and move into the frontend directory:
```bash
cd frontend
```

Install dependencies:
```bash
npm install
```

---

## ▶️ Running the Application

The frontend and backend must run simultaneously in separate terminals.

### Start the Backend
From the `backend/` directory, with the virtual environment activated:
```bash
python -m uvicorn app.main:app --reload --port 8000
```

- **Backend URL:** `http://localhost:8000`
- **FastAPI Swagger documentation:** `http://localhost:8000/docs`

### Start the Frontend
From the `frontend/` directory:
```bash
npm run dev
```

- **Frontend URL:** `http://localhost:5173`

Open the frontend URL in your browser to access CivicResolve.

If you are running the backend on a different address or port, configure the frontend API base URL using the `VITE_API_BASE_URL` environment variable supported by the frontend API configuration.

---

## 🔄 Application Workflow

### Citizen Workflow
```text
Citizen Opens Platform
        |
        v
Registers a Complaint
        |
        v
Adds Description, Photo and GPS
        |
        v
Duplicate Complaint Check
        |
        v
AI-Based Complaint Analysis
        |
        v
Department and Priority Recommendation
        |
        v
Complaint Awaits Admin Review
        |
        v
Citizen Tracks Complaint
        |
        v
Officer Completes Work
        |
        v
Citizen Verifies Resolution
```

### Administrator Workflow
```text
New Complaint
        |
        v
Review AI Recommendation
        |
        v
Verify Department and Priority
        |
        v
Approve / Modify / Reject
        |
        v
Select Department Officer
        |
        v
Assign Complaint
        |
        v
Monitor Progress
```

### Officer Workflow
```text
Officer Login
        |
        v
Select Department / Officer
        |
        v
View Assigned Complaints
        |
        v
Accept Complaint
        |
        v
Update Work Progress
        |
        v
Upload Before / After Evidence
        |
        v
Mark Work Completed
        |
        v
Citizen Verification
```

### Complaint Status Lifecycle
```text
Awaiting Admin Review
        |
        v
Under Admin Review
        |
        v
Assigned
        |
        v
Accepted by Officer
        |
        v
In Progress
        |
        v
Work Completed
        |
        v
Awaiting Citizen Verification
        |
        v
Resolved
```

A complaint can also be reopened when the citizen reports that the issue has not been resolved.

---

## 🔌 API Documentation

CivicResolve exposes REST API endpoints through FastAPI.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/complaints` | Submit a complaint |
| `POST` | `/api/complaints/analyze` | Analyse complaint text |
| `POST` | `/api/complaints/check-duplicate` | Check possible duplicates |
| `GET` | `/api/complaints/public/{id}` | Retrieve public complaint details |
| `POST` | `/api/complaints/public/{id}/verify` | Verify or reopen a resolution |
| `POST` | `/api/complaints/{id}/support` | Support an existing complaint |
| `GET` | `/api/admin/complaints` | Retrieve complaints for administration |
| `GET` | `/api/admin/analytics` | Retrieve administrative analytics |
| `POST` | `/api/admin/complaints/{id}/approve` | Approve and assign a complaint |
| `POST` | `/api/admin/complaints/{id}/reject` | Reject a complaint |
| `GET` | `/api/officers` | Retrieve officers |
| `GET` | `/api/officers/me/complaints` | Retrieve assigned complaints |
| `PUT` | `/api/officers/complaints/{id}/status` | Update complaint progress |

Additional Help Centre endpoints cover document retrieval, AI questions, diagnostics and PDF administration.

For complete API specifications and request details, run the backend and open:
`http://localhost:8000/docs`

---

## 🧠 Machine Learning and AI

CivicResolve uses a hybrid AI architecture rather than relying on a single model.

### Department Classification
The department-classification pipeline uses:
- Multilingual text preprocessing.
- Word-level TF-IDF features.
- Character-level TF-IDF features.
- A supervised machine-learning classifier.
- Google Gemini semantic analysis.
- Deterministic department rules.
- Confidence and conflict checks.

### Priority Classification
The priority component recommends one of four levels based on the reported severity, public safety implications, health risks and urgency.

### Hybrid Decision Process
```text
Complaint Description
        |
        v
Language and Text Normalization
        |
   +----+----+
   |         |
   v         v
Machine   Gemini
Learning  Semantic
Prediction Analysis
   |         |
   +----+----+
        |
        v
Rule-Based Validation
        |
        v
Confidence / Conflict Check
        |
        v
Administrator Verification
        |
        v
Final Assignment
```

AI output is advisory. The administrator retains authority over the final department, priority and officer assignment.

### Model Evaluation
The repository's technical documentation contains results from multiple model versions. Dataset sizes, model configurations and reported metrics differ between versions.

For this reason, this README does not present one accuracy percentage as the definitive performance of the current system. Refer to the model metadata, training scripts and technical documentation when reviewing model evaluation.

The documented training command is:
```bash
python -m backend.ml.train_model
```

Run it from the repository root with the required Python dependencies installed. Check the training script for its current dataset and output paths before retraining.

---

## 📚 Municipal Help Centre

The Municipal Help Centre provides a document-based information assistant for citizens.

Its workflow includes:
1. An administrator uploads an official PDF document.
2. The backend extracts text from individual pages using `pypdf`.
3. Extracted text is divided into overlapping chunks.
4. Document metadata and page references are retained.
5. Gemini generates summaries and key provisions.
6. An administrator reviews and verifies the document.
7. Citizens ask questions about the available municipal information.
8. The retrieval engine selects relevant passages.
9. Gemini generates a response using retrieved document context.
10. The response displays official source information and page references.

### Help Centre Capabilities
- Department-wise municipal information.
- PDF ingestion and processing.
- Document summaries.
- Retrieval-based question answering.
- English, Marathi, Hindi and Hinglish support.
- Official document and page references.
- Administrative document verification.
- Pre-complaint diagnostic questions.
- Evidence checklist generation.
- Complaint draft preparation.

The assistant is intended to explain available official documents in accessible language. Its responses should not be treated as a replacement for an official legal decision or municipal authority.

---

## ⚠️ Current Limitations

CivicResolve is currently a prototype. The following limitations should be considered:

- **In-memory storage:** Demonstration data is held in memory and may reset when the backend restarts.
- **Prototype authentication:** Admin and officer login flows are simplified for demonstration.
- **Image storage:** Uploaded photographs are handled as Base64 data rather than a production cloud-storage service.
- **ML dataset:** The training data is a project prototype dataset and requires further validation on independently collected municipal complaints.
- **AI dependency:** Gemini-based functionality requires a valid API key and network access.
- **Evaluation:** Model metrics and other AI features require independent testing and reproducible evaluation.
- **Municipal integration:** The project is not documented as integrated with a live municipal complaint-management infrastructure.

Do not use the current demonstration authentication or storage setup as-is for a production municipal deployment.

---

## 🚀 Future Enhancements

Potential improvements include:
- PostgreSQL or MySQL database integration.
- Secure JWT authentication and role-based access control.
- Cloud image storage using services such as AWS S3 or Cloudinary.
- Mobile application for field officers.
- GIS-based grievance heatmaps.
- Push notifications and SMS updates.
- Larger, independently verified multilingual datasets.
- Expanded language and dialect support.
- Formal evaluation of duplicate detection and document-answer accuracy.
- Integration with municipal government systems.

---

## 🧪 Testing

The repository includes a test file for the AI Rules Assistant:

```bash
python -m pytest test_ai_rules_assistant.py
```

Run tests from the repository root after installing the required test dependencies.
Test results depend on the current environment and configuration. Do not assume all external AI integrations can be tested without the required API credentials.

---

## 🤝 Contributing

Contributions, suggestions and bug reports are welcome.

To contribute:
1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test the updated functionality.
5. Commit your changes.
6. Open a pull request describing the changes.

Please keep the existing department taxonomy and administrator verification workflow consistent when modifying the classification or assignment logic.

---

## 📄 License

No open-source license has been specified for this repository yet.
Until a license is added, do not assume that the source code is available for unrestricted reuse, modification or redistribution.

---

## 👨‍💻 Author

**Rehan Patel**  
**Project:** CivicResolve  
**GitHub:** [@Rehanpatel3858](https://github.com/Rehanpatel3858)  
**Repository:** [CivicResolve on GitHub](https://github.com/Rehanpatel3858/Report.Track.Resolve)

<p align="center">
  <b>CivicResolve — Making Civic Grievance Management More Accessible, Transparent and Intelligent.</b>
</p>

