# Jonoshomadhan — জনসমাধান

<h3 align="center">Citizen Service Management System</h3>

<p align="center">
  <strong>নাগরিকের সমস্যা, সমাধানের অগ্রযাত্রা।</strong>
</p>

<p align="center">
  <img src="assets/jonoshomadhan_logo.png" alt="Jonoshomadhan logo" width="360">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/GUI-Tkinter-FFCA28?style=for-the-badge" alt="Tkinter">
  <img src="https://img.shields.io/badge/ML-Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Storage-JSON-222222?style=for-the-badge&logo=json&logoColor=white" alt="JSON">
  <img src="https://img.shields.io/badge/Platform-Desktop-0078D4?style=for-the-badge" alt="Desktop application">
  <img src="https://img.shields.io/badge/Status-Academic%20Prototype-15966D?style=for-the-badge" alt="Academic prototype">
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#key-features">Features</a> ·
  <a href="#system-workflow">Workflow</a> ·
  <a href="#machine-learning-component">Machine Learning</a> ·
  <a href="#technology-stack">Technology</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#project-structure">Project Structure</a>
</p>

---

## Overview

**Jonoshomadhan (জনসমাধান)** is a Python desktop application prototype for managing citizen service requests and their resolution workflow. It provides a centralized interface for recording civic complaints, organizing them by category and administrative area, assigning responsible officers, tracking work orders, and reviewing completion.

The application also includes an **AI-assisted complaint classification** feature. When a complaint description is entered, a trained machine learning pipeline suggests a likely category. The suggestion is advisory: the user can accept it or select a different category.

The current implementation is intended for academic demonstration and local use. It uses Tkinter for the desktop interface and JSON files for local persistence.

## Project Goals

- Provide a structured way to register and manage citizen complaints.
- Organize requests by corporation, ward, category, and location.
- Support department and officer assignment.
- Track work orders and their progress.
- Record completion verification separately from work-order status.
- Provide summaries, operational reporting, and CSV export.
- Assist complaint categorization using a machine learning model.

## Key Features

### Administrative dashboard
- View an overview of service requests and their statuses.
- Review request records in an organized register.
- Search and refresh records.
- View summary statistics, including resolution-related metrics.

### Citizen service request management
- Create service requests with a unique request ID.
- Record complaint descriptions, categories, locations, and administrative information.
- View and update existing requests.
- Delete records with confirmation.
- Persist request data in JSON storage.

### Department and officer management
- Maintain corporation and department reference data.
- Manage officer information.
- Associate requests with responsible departments and officers.

### Work order management
- Create work orders for service requests.
- Update work-order progress.
- Submit completed work for verification.
- Approve or reject completion and record verification notes.
- Keep work-order completion and complaint resolution as distinct workflow states.

### Reporting and export
- Generate service-request summaries.
- Review status, category, and department distributions.
- Export records to CSV for further review.

### AI-assisted complaint classification
- Suggest one of five complaint categories from the written description.
- Display the predicted category and, when supported, the model's highest class probability.
- Allow the user to accept the suggestion or choose another category.
- Record prediction and user-action history in a JSON file.

## Application Preview

### Administrative dashboard

<p align="center">
  <img src="https://github.com/user-attachments/assets/bf7d85ba-ff40-4eb1-9723-4aeb1c333666" alt="Jonoshomadhan administrative dashboard" width="900">
</p>

### Work order management

<p align="center">
  <img src="https://github.com/user-attachments/assets/1473a7c0-ac29-40f7-aeff-a40e8423ae06" alt="Jonoshomadhan work order management screen" width="900">
</p>

## System Workflow

The following diagram summarizes the main service-request lifecycle.

```mermaid
flowchart TD
    A([New service request]) --> B[Register complaint]
    B --> C[Review request]
    C --> D[Assign department and officer]
    D --> E[Create work order]
    E --> F[Update work progress]
    F --> G[Submit completed work]
    G --> H{Verification}
    H -->|Approved| I([Mark request resolved])
    H -->|Rejected| J[Return for further work]
    J --> F
```

## Machine Learning Component

The project includes a text-classification workflow for suggesting a category from a complaint description.

### Dataset

The prototype uses a **self-created synthetic dataset** at `ml_module/dataset/synthetic_complaints.csv`. It contains 100 sample complaints across five categories, with 20 samples per category:

1. Waste Management
2. Road Maintenance
3. Drainage
4. Street Lighting
5. Public Facilities

The data is synthetic and is not a collection of verified, real-world citizen complaints.

### Training and evaluation approach

- Split: 80% training data and 20% test data.
- Split configuration: `random_state=42` and `stratify=y`.
- Text representation: TF-IDF with lowercase normalization, English stop-word removal, and unigram/bigram features.
- Algorithms compared: Multinomial Naive Bayes, Logistic Regression, Linear SVM, and Random Forest.
- Evaluation metrics: accuracy, macro precision, macro recall, and macro F1-score.
- Trained pipelines are saved with Joblib in `ml_module/models/`.

### Recorded model results

The following results are recorded in `ml_module/evaluation/model_results.csv`:

| Model | Accuracy | Macro Precision | Macro Recall | Macro F1-score |
|---|---:|---:|---:|---:|
| Multinomial Naive Bayes | 65% | 71.33% | 65% | 65.37% |
| Logistic Regression | 70% | 74% | 70% | 70.95% |
| Linear SVM | 70% | 74% | 70% | 70.95% |
| Random Forest | **75%** | **78%** | **75%** | **75.40%** |

Random Forest achieved the highest recorded accuracy and macro F1-score on this test split, so its saved pipeline is used by the current prediction service.

> **Evaluation limitation:** The test set contains only 20 synthetic samples. These results are preliminary prototype measurements, not evidence of production-level or real-world municipal performance. The displayed maximum class probability is a model output and should not be interpreted as a calibrated guarantee that a prediction is correct.

### ML workflow files

| File or directory | Responsibility |
|---|---|
| `ml_module/dataset/` | Synthetic source data and prepared train/test CSV files |
| `ml_module/preprocessing/` | Dataset inspection, quality checks, splitting, and TF-IDF exploration |
| `ml_module/models/train_models.py` | Train and evaluate the four classifier pipelines |
| `ml_module/models/*.joblib` | Serialized trained pipelines |
| `ml_module/evaluation/` | Model comparison results and confusion-matrix outputs |
| `ml_module/prediction_service.py` | Load the saved Random Forest pipeline and predict complaint categories |
| `ml_module/prediction_history.py` | Record and update AI prediction history |

## Technology Stack

| Technology | Use |
|---|---|
| Python | Application logic and ML workflow |
| Tkinter | Desktop graphical user interface |
| JSON | Local application data persistence |
| pandas | Dataset and evaluation-result handling |
| scikit-learn | TF-IDF and machine learning pipelines |
| Joblib | Saving and loading trained model pipelines |
| Matplotlib | Confusion-matrix visualization |
| CSV | Dataset, evaluation output, and report export |
| Git and GitHub | Version control and source-code hosting |

The application follows a modular, object-oriented design. GUI code, business logic, data models, storage operations, and machine learning functionality are separated into dedicated modules.

## Installation

### Prerequisites

- Python 3.10 or later.
- Git.
- Tkinter available in the Python installation.
- Windows is the primary development environment.

### 1. Clone the repository

```bash
git clone https://github.com/MominurIslamRoby/Jonoshomadhan.git
cd Jonoshomadhan
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt**

```cmd
.venv\Scripts\activate.bat
```

If PowerShell blocks script execution for the current terminal session, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install pandas scikit-learn joblib matplotlib
```

Tkinter is normally included with the standard Windows Python installer. If it is unavailable, check or repair the Python installation and ensure the Tcl/Tk component is installed.

### 5. Run the application

```bash
python main.py
```

The desktop application should open after the required dependencies and local project files are available.

## Training the Machine Learning Models

The repository includes prepared training and testing CSV files. To retrain all four classifier pipelines from the project root, run:

```bash
python ml_module/models/train_models.py
```

The script reads:

- `ml_module/dataset/train.csv`
- `ml_module/dataset/test.csv`

It trains the four pipelines, prints evaluation metrics, saves model artifacts under `ml_module/models/`, and writes the model comparison CSV and confusion-matrix CSV files under `ml_module/evaluation/`.

The current desktop prediction service loads the saved `random_forest.joblib` pipeline. Retraining replaces the corresponding saved artifacts, so review the evaluation output before using newly generated models.

## Running the AI Integration Tests

From the repository root:

```bash
python test_ai_integration.py
```

The test suite covers prediction-history operations, persistence, invalid inputs and actions, model-loading failure handling, and prediction-service compatibility. These tests use temporary files and mocked model loading; they are not an evaluation of real-world classification accuracy.

## Project Structure

```text
Jonoshomadhan/
├── assets/
│   ├── jonoshomadhan_logo.png
│   └── jonoshomadhan_icon.png
├── data/
│   ├── ai_prediction_history.json
│   ├── corporations.json
│   ├── departments.json
│   ├── issues.json
│   ├── officers.json
│   └── work_orders.json
├── ml_module/
│   ├── dataset/
│   │   ├── synthetic_complaints.csv
│   │   ├── train.csv
│   │   ├── test.csv
│   │   ├── inspect_dataset.py
│   │   └── prepare_dataset.py
│   ├── preprocessing/
│   │   ├── check_data_quality.py
│   │   ├── inspect_csv.py
│   │   ├── split_dataset.py
│   │   └── tfidf_features.py
│   ├── models/
│   │   ├── train_models.py
│   │   ├── test_predictions.py
│   │   └── *.joblib
│   ├── evaluation/
│   │   ├── model_results.csv
│   │   ├── *_confusion_matrix.csv
│   │   ├── *_confusion_matrix.png
│   │   └── visualize_confusion_matrices.py
│   ├── prediction_service.py
│   └── prediction_history.py
├── main.py
├── interface.py
├── models.py
├── issue_manager.py
├── officer_manager.py
├── work_order_manager.py
├── report_manager.py
├── storage.py
├── test_ai_integration.py
└── README.md
```

## Core Application Modules

| Module | Responsibility |
|---|---|
| `main.py` | Initializes core components and launches the application |
| `interface.py` | Tkinter interface and user interactions |
| `models.py` | Application data model definitions |
| `issue_manager.py` | Citizen service request operations |
| `officer_manager.py` | Officer-related operations |
| `work_order_manager.py` | Work-order lifecycle and verification operations |
| `report_manager.py` | Reporting and CSV export |
| `storage.py` | JSON file read/write operations |
| `ml_module/prediction_service.py` | AI category prediction |
| `ml_module/prediction_history.py` | AI prediction-history management |

## Data Management

The current prototype stores application records locally as JSON files.

| File | Purpose |
|---|---|
| `data/corporations.json` | Corporation reference records |
| `data/departments.json` | Department reference records |
| `data/officers.json` | Officer records |
| `data/issues.json` | Citizen service requests |
| `data/work_orders.json` | Work-order records |
| `data/ai_prediction_history.json` | AI predictions and subsequent user actions |

JSON storage is suitable for this local prototype. A production multi-user deployment would require a database, access controls, backups, and additional operational safeguards.

## Scope and Disclaimer

Jonoshomadhan is an independently developed academic software prototype.

- Sample corporation, officer, complaint, and work-order records are demonstration data.
- The project is not an officially endorsed, commissioned, or deployed system of any Bangladesh City Corporation.
- It does not connect to government databases or official public-service infrastructure.
- The current application is a local desktop prototype, not a hosted citizen portal.
- AI category suggestions are experimental and should be reviewed by a human user.
- The synthetic dataset and small test split are not sufficient to establish real-world model reliability.

## Roadmap

Potential future improvements include:

- [ ] Replace local JSON persistence with a relational database.
- [ ] Add secure authentication and role-based access control.
- [ ] Develop a citizen-facing web or mobile portal.
- [ ] Add online complaint submission and status tracking.
- [ ] Introduce notifications and service-level monitoring.
- [ ] Add geographical complaint visualization.
- [ ] Collect and validate a larger, representative complaint dataset.
- [ ] Evaluate models using cross-validation and a more substantial held-out test set.
- [ ] Improve multilingual complaint classification, including Bangla text support.
- [ ] Add deployment, backup, and audit capabilities.

## Academic Project

| Item | Details |
|---|---|
| Project | Jonoshomadhan — জনসমাধান |
| Category | Civic Technology / Citizen Service Management |
| Application | Python desktop prototype |
| Institution | American International University-Bangladesh |
| Developer | Mominur Islam Roby |

## Developer

<p align="center">
  <strong>Mominur Islam Roby</strong><br>
  Student Developer · Python · Software Development
</p>

<p align="center">
  <a href="https://github.com/MominurIslamRoby">
    <img src="https://img.shields.io/badge/GitHub-MominurIslamRoby-181717?style=for-the-badge&logo=github" alt="GitHub profile">
  </a>
  <a href="https://github.com/MominurIslamRoby/Jonoshomadhan">
    <img src="https://img.shields.io/badge/Repository-Jonoshomadhan-2EA44F?style=for-the-badge&logo=github" alt="Jonoshomadhan repository">
  </a>
</p>

---

<p align="center">
  <img src="assets/jonoshomadhan_icon.png" alt="Jonoshomadhan icon" width="52">
</p>

<h3 align="center">জনসমাধান · JONOSHOMADHAN</h3>

<p align="center"><strong>Building a more organized approach to citizen service management.</strong></p>

<p align="center">Made in Bangladesh 🇧🇩</p>
