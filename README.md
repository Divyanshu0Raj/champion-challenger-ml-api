🏆 Champion–Challenger ML API

A production-oriented Champion–Challenger machine learning API that safely tests a new ML model against the current production model using a 90/10 traffic split.

The project combines:

FastAPI for model serving

scikit-learn for ML models and evaluation

MySQL for prediction/feedback storage

Joblib for serialized model artifacts

A 90% Champion / 10% Challenger traffic router

Offline experiment analysis

Promotion eligibility checks

Champion backup and rollback support

Current implementation: this repository contains the core Champion–Challenger workflow. Model promotion replaces the Champion artifact on disk and creates a backup; the running API should be restarted or its predictor reload method invoked after promotion so the in-memory model reflects the new artifact.

🎯 Why This Project?

In production ML, a newly trained model should not automatically replace the existing production model.

A safer workflow is:

                  New ML Model
                       │
                       ▼
                  Challenger
                       │
                       │ 10% traffic
                       ▼
                 Real Requests
                       │
                       ▼
                    MySQL
                       │
                 Real Outcomes
                       │
                       ▼
                 Model Metrics
                       │
             ┌─────────┴─────────┐
             │                   │
          Champion           Challenger
             │                   │
             └─────────┬─────────┘
                       ▼
              Promotion Check
                       │
                Challenger wins?
                  /          \
                NO            YES
                │              │
                ▼              ▼
          Keep Champion    Backup Champion
                               │
                               ▼
                     Promote Challenger

The goal is to reduce the risk of replacing a production model with a model that looked better offline but performs worse on real-world traffic.

🚀 Core Features

✅ FastAPI REST API

✅ 90/10 Champion–Challenger traffic routing

✅ Logistic Regression Champion

✅ Random Forest Challenger

✅ Pydantic request/response validation

✅ MySQL prediction logging

✅ Unique request_id for prediction → outcome tracking

✅ Experiment ID tracking

✅ Prediction probability logging

✅ /feedback endpoint for real outcomes

✅ Accuracy, precision, recall and F1 evaluation

✅ Offline analyze_results.py

✅ Promotion eligibility checks

✅ Minimum Challenger sample requirement

✅ Minimum accuracy improvement requirement

✅ Champion backup before promotion

✅ Rollback method

✅ Model reload capability in ModelPredictor

🏗️ Actual Repository Structure

The current GitHub repository contains the following top-level structure:

champion-challenger-ml-api/
│
├── app/
│   │
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── router.py
│   │   └── schema.py
│   │
│   ├── models/
│   │   ├── champion_model.pkl
│   │   └── challenger_model.pkl
│   │
│   └── services/
│       ├── evaluator.py
│       ├── logger.py
│       ├── model_manager.py
│       └── predictor.py
│
├── analyze_results.py
├── requirements.txt
├── train_models.py
├── .gitignore
└── README.md

The repository currently contains train_models.py at the root and does not contain a committed test_50_requests.py or app/logs/ directory. citeturn0view0turn1view0turn2view0turn2view1turn2view2

📂 Project Files Explained

train_models.py

Creates the example ML dataset, trains both models, evaluates them on a held-out test set, and saves the resulting model artifacts.

The current training script:

Generates 5,000 synthetic applicant records

Uses:

age

income

credit_score

existing_loans

employment_years

Creates an approved target

Performs an 80/20 train-test split

Trains:

Logistic Regression → Champion

Random Forest → Challenger

Prints accuracy, precision, recall and classification reports

Saves:

app/models/champion_model.pkl
app/models/challenger_model.pkl

The repository's training script uses random_state=42 for reproducibility in the data generation, split and Random Forest configuration. citeturn5view2

Run it

python3 train_models.py

app/main.py

The main FastAPI application.

It connects the routing, prediction, logging, evaluation and model-management components.

Current endpoints:

Method

Endpoint

Purpose

GET

/

API status

GET

/health

Health check

GET

/experiment

Show 90/10 experiment configuration

POST

/predict

Make a production prediction

POST

/feedback

Save the actual outcome

GET

/metrics

Compare Champion and Challenger

GET

/promotion-check

Check Challenger promotion eligibility

POST

/promote

Promote Challenger if eligible

The current main.py selects one model using TrafficRouter, logs the selected model's prediction to MySQL, and returns the selected model in model_used. citeturn4view0

app/core/config.py

Contains experiment configuration:

CHALLENGER_TRAFFIC_PERCENT = 0.10

EXPERIMENT_ID = "experiment-001"

MIN_EVALUATION_SAMPLES = 100

MIN_ACCURACY_IMPROVEMENT = 0.01

Meaning

CHALLENGER_TRAFFIC_PERCENT
        ↓
10% Challenger traffic


EXPERIMENT_ID
        ↓
Identifies the experiment


MIN_EVALUATION_SAMPLES
        ↓
Minimum Challenger evaluated samples


MIN_ACCURACY_IMPROVEMENT
        ↓
Required accuracy improvement

These are the current values in the repository. citeturn4view1

app/core/router.py

Implements the traffic split.

The router generates a random value and sends approximately:

90% → Champion
10% → Challenger

Conceptually:

random_value = random.random()

if random_value < 0.10:
    return "challenger"

return "champion"

Because this is probabilistic routing, 50 requests might produce:

Champion:   44
Challenger:  6

rather than exactly:

Champion:   45
Challenger: 5

With more traffic, the observed distribution should generally approach the configured split. The repository's router is the component responsible for this decision. citeturn3view6

app/core/schema.py

Contains Pydantic schemas for API validation.

PredictRequest

Current features:

{
  "age": 34,
  "income": 52000,
  "credit_score": 690,
  "existing_loans": 1,
  "employment_years": 4
}

PredictResponse

Returns:

{
  "request_id": "...",
  "prediction": "approved",
  "probability": 0.99,
  "model_used": "champion",
  "timestamp": "..."
}

FeedbackRequest

Used to submit the real outcome:

{
  "request_id": "...",
  "actual_outcome": "approved"
}

app/services/predictor.py

Responsible for loading and executing the ML models.

It:

Locates the model directory.

Loads champion_model.pkl.

Loads challenger_model.pkl.

Builds a Pandas DataFrame using the expected feature names.

Runs .predict().

Runs .predict_proba().

Returns prediction, probability and model name.

The current predictor also contains:

reload_models()

which reloads both model artifacts from disk. citeturn5view0

Feature order

age
income
credit_score
existing_loans
employment_years

Keeping this order consistent between training and inference is important.

app/services/logger.py

Handles MySQL prediction logging and feedback updates.

When /predict is called, it stores:

request_id
experiment_id
timestamp
model_used
input_features
prediction
probability
actual_outcome = NULL

When /feedback is called, the existing row is updated using the same request_id.

The current logger uses MySQL Connector/Python and connects to the champion_challenger database. citeturn6view0

app/services/evaluator.py

Reads predictions from MySQL where:

actual_outcome IS NOT NULL

and calculates:

Accuracy

Precision

Recall

F1 Score

Number of evaluated samples

It evaluates:

Champion

and:

Challenger

separately. citeturn5view1

Important current behavior

The evaluator currently filters by model_used and actual_outcome, but does not filter by experiment_id.

Therefore, if multiple experiments are stored in the same predictions table, the current /metrics and promotion checks operate across all evaluated rows for each model.

For a multi-experiment production system, experiment-level filtering should be added.

app/services/model_manager.py

Handles model promotion and rollback operations.

Promotion checks

The current logic checks:

Challenger has at least MIN_EVALUATION_SAMPLES.

Both accuracy values are available.

Challenger accuracy exceeds Champion accuracy by at least MIN_ACCURACY_IMPROVEMENT.

Current configuration:

Minimum Challenger samples = 100

Minimum accuracy improvement = 0.01

The current implementation then:

Backup Champion
      ↓
Copy Challenger
      ↓
Replace champion_model.pkl

It also contains a rollback method that can restore a supplied Champion backup. citeturn4view2

Important current behavior

The current /promote endpoint calls model_manager.promote_challenger(), but main.py does not currently call predictor.reload_models() afterward. citeturn4view0turn5view0

Therefore, after a promotion, restart FastAPI to guarantee that the in-memory Champion model matches the new champion_model.pkl.

A future improvement is to call:

predictor.reload_models()

immediately after successful promotion.

app/models/champion_model.pkl

The current production/Champion model artifact.

The training script creates this from:

LogisticRegression(max_iter=1000)

and saves it to:

app/models/champion_model.pkl

citeturn5view2

app/models/challenger_model.pkl

The model currently being tested.

The training script creates it using:

RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

and saves it to:

app/models/challenger_model.pkl

citeturn5view2

analyze_results.py

Offline analysis script.

It is separate from the live FastAPI service and is intended for analyzing stored experiment results.

Use it after prediction outcomes have been recorded in MySQL.

python3 analyze_results.py

It calculates and reports model performance metrics.

requirements.txt

Contains the Python packages needed by the project.

Install them with:

pip install -r requirements.txt

.gitignore

Prevents local/generated/sensitive files from being committed.

Do not commit:

.venv/
.env
__pycache__/
database credentials
secret keys
local logs
model backups that should remain local

🧠 How the Complete System Works

1. Train the models

Run:

python3 train_models.py

This produces:

champion_model.pkl
challenger_model.pkl

2. Start FastAPI

From the repository root:

uvicorn app.main:app --reload

Unless another port is explicitly configured, Uvicorn's default is:

http://127.0.0.1:8000

Swagger UI:

http://127.0.0.1:8000/docs

You can choose another port with:

uvicorn app.main:app --reload --port 8006

🧪 API Usage

Check API

GET /

Expected:

{
  "message": "Champion-Challenger ML API is running"
}

Health Check

GET /health

Expected:

{
  "status": "healthy"
}

Check Experiment Configuration

GET /experiment

Expected structure:

{
  "experiment": "90/10 Champion-Challenger",
  "challenger_traffic_percentage": 0.1,
  "champion_traffic_percentage": 0.9
}

🔮 Make a Prediction

POST /predict

Request:

{
  "age": 34,
  "income": 52000,
  "credit_score": 690,
  "existing_loans": 1,
  "employment_years": 4
}

Possible response:

{
  "request_id": "b3f1c2a4-9e21-4d3e-8a2f-1234567890ab",
  "prediction": "approved",
  "probability": 0.992,
  "model_used": "champion",
  "timestamp": "2026-08-28T10:42:11Z"
}

The important field for the experiment is:

model_used

It tells you whether that request was handled by Champion or Challenger.

🔗 Submit the Real Outcome

Once the actual outcome becomes available:

POST /feedback

Example:

{
  "request_id": "b3f1c2a4-9e21-4d3e-8a2f-1234567890ab",
  "actual_outcome": "approved"
}

The API updates the same MySQL row using request_id.

🗄️ MySQL Setup

Create the database:

CREATE DATABASE champion_challenger;

USE champion_challenger;

Create the prediction table:

CREATE TABLE predictions (

    request_id VARCHAR(36) PRIMARY KEY,

    experiment_id VARCHAR(36) NOT NULL,

    timestamp DATETIME NOT NULL,

    model_used VARCHAR(20) NOT NULL,

    input_features JSON NOT NULL,

    prediction VARCHAR(20) NOT NULL,

    probability FLOAT NOT NULL,

    actual_outcome VARCHAR(20) NULL

);

Inspect experiment traffic

SELECT
    model_used,
    COUNT(*) AS total_predictions
FROM predictions
GROUP BY model_used;

Calculate observed traffic percentage

SELECT
    model_used,
    COUNT(*) AS total_predictions,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM predictions),
        2
    ) AS traffic_percentage
FROM predictions
GROUP BY model_used;

📊 Analyze Results

After feedback has been submitted:

python3 analyze_results.py

The evaluation process compares:

                 Champion     Challenger
                    │              │
                    ├─ Accuracy    │
                    ├─ Precision   │
                    ├─ Recall      │
                    └─ F1 Score    │

🔍 Check Promotion Eligibility

Use:

GET /promotion-check

The endpoint checks the current MySQL evaluation results against:

MIN_EVALUATION_SAMPLES = 100
MIN_ACCURACY_IMPROVEMENT = 0.01

Example decision:

{
  "promotion": {
    "eligible": false,
    "reason": "Not enough Challenger evaluation samples."
  }
}

🚀 Promote Challenger

If the Challenger satisfies the promotion rules:

POST /promote

The current workflow is:

Challenger eligible
       ↓
Backup Champion
       ↓
Copy Challenger artifact
       ↓
Replace champion_model.pkl
       ↓
Restart API / reload predictor
       ↓
New Champion active

The old Champion backup is retained for rollback.

🔙 Rollback

ModelManager includes a rollback operation.

Conceptually:

Current Champion
      │
      │ problem
      ▼
Backup
      │
      ▼
Restore previous Champion

The backup file is created during promotion.

⚠️ Important Production Notes

This is a production-oriented learning project, not a complete production deployment.

There are several areas that should be improved before using the system for real business decisions.

1. Environment Variables

The current repository uses a placeholder MySQL password in the database configuration:

YOUR_MYSQL_PASSWORD

Move credentials to environment variables before production.

Example:

MYSQL_HOST
MYSQL_USER
MYSQL_PASSWORD
MYSQL_DATABASE

Never commit real database credentials.

2. Experiment Isolation

The current evaluator does not filter metrics by experiment_id.

If you run multiple experiments, add experiment-level filtering so:

experiment-001

does not get mixed with:

experiment-002

3. Statistical Testing

The current promotion rule uses a simple accuracy threshold.

For production, consider:

confidence intervals

statistical significance

appropriate hypothesis testing

minimum effect size

business KPIs

A Challenger being 0.2% better on a small sample should not automatically trigger promotion.

4. Model Reload

The predictor has a reload_models() method, but the current /promote route does not call it automatically.

After promotion, restart the API:

uvicorn app.main:app --reload

or update the promotion flow to call:

predictor.reload_models()

after a successful promotion.

5. 90/10 Traffic Is Random

The system does not guarantee exactly:

90 requests Champion
10 requests Challenger

for every 100 requests.

It implements a probability-based traffic split.

For example:

50 requests

Champion     47
Challenger    3

is possible.

Larger samples produce a more stable observed distribution.

🌍 Where Champion–Challenger Systems Can Be Used

The architecture is useful whenever a new ML model needs to be introduced without immediately exposing all production traffic to it.

💳 Financial Services

Credit risk

Loan approval

Default prediction

Fraud detection

Champion → Existing risk model
Challenger → New risk model

🛒 E-commerce

Recommendation systems

Search ranking

Purchase prediction

Customer segmentation

🎬 Media & Streaming

Content recommendations

Feed ranking

Engagement prediction

Personalization

📢 Advertising

Click-through-rate prediction

Conversion prediction

Ad ranking

Audience targeting

🏭 Manufacturing

Predictive maintenance

Failure prediction

Quality inspection

Anomaly detection

🚚 Logistics

Delivery-time prediction

Demand forecasting

Route optimization

Fleet maintenance

🔐 Production Architecture Improvements

A larger production implementation could add:

                    API Gateway
                         │
                         ▼
                   FastAPI Service
                         │
                  Traffic Router
                   /          \
                  /            \
           Champion          Challenger
                \                /
                 \              /
                    MySQL
                      │
                      ▼
                Monitoring
                      │
              ┌───────┴────────┐
              ▼                ▼
          Evaluation       Alerts
              │
              ▼
        Model Registry
              │
              ▼
        Promotion System
              │
              ▼
          Rollback

Recommended future components:

Docker

CI/CD

MLflow

Model registry

Prometheus

Grafana

Cloud deployment

Secret management

Statistical testing

Drift monitoring

Automated rollback

Authentication

HTTPS

Database connection pooling

🧪 Suggested Experiment Workflow

For a learning/demo run:

Step 1

Train models:

python3 train_models.py

Step 2

Start MySQL.

Step 3

Start FastAPI:

uvicorn app.main:app --reload

Step 4

Open:

http://127.0.0.1:8000/docs

Step 5

Call:

GET /experiment

Step 6

Send many:

POST /predict

requests.

Step 7

Record the returned request_id.

Step 8

When the actual outcome is known, call:

POST /feedback

Step 9

Analyze:

python3 analyze_results.py

Step 10

Check:

GET /promotion-check

Step 11

If eligible:

POST /promote

Step 12

Restart/reload the API so the new Champion artifact is loaded into memory.

🧩 Why the Architecture Is Split Into Services

The project deliberately separates responsibilities.

main.py
   │
   ├── router.py
   │
   ├── predictor.py
   │
   ├── logger.py
   │
   ├── evaluator.py
   │
   └── model_manager.py

This means:

Router

Controls who gets the request.

Predictor

Controls how the model predicts.

Logger

Controls how prediction data is stored.

Evaluator

Controls how model performance is measured.

Model Manager

Controls how model versions are promoted and restored.

This separation makes the project easier to maintain and extend.

📚 Learning Objectives

This project helps demonstrate practical understanding of:

ML model training

Model serialization

Model serving

FastAPI

REST APIs

Request validation

Traffic routing

A/B testing

Experiment tracking

MySQL persistence

Feedback collection

Offline model evaluation

Model promotion

Model backup

Rollback

MLOps architecture

🔮 Future Roadmap

✅ Train Champion and Challenger
✅ Save model artifacts
✅ FastAPI prediction API
✅ 90/10 traffic routing
✅ MySQL prediction logging
✅ Request ID tracking
✅ Feedback endpoint
✅ Metrics endpoint
✅ Offline analysis
✅ Promotion eligibility
✅ Champion backup
✅ Rollback implementation

🚧 Automatic predictor reload after promotion
🚧 Experiment-level metric filtering
🚧 Secure environment-based configuration
🚧 Statistical significance testing
🚧 Model versioning
🚧 Model registry
🚧 Automated rollback
🚧 Monitoring dashboard
🚧 Data/model drift detection
🚧 Docker
🚧 CI/CD
🚧 Cloud deployment

🛠️ Technology Stack

Technology

Purpose

Python

Application and ML logic

FastAPI

REST API

Uvicorn

API server

Pydantic

Request/response validation

Pandas

Feature preparation

NumPy

Synthetic training data

scikit-learn

ML models and evaluation

Joblib

Model serialization

MySQL

Prediction and outcome storage

mysql-connector-python

MySQL connectivity

⭐ Portfolio Value

This project goes beyond a basic:

Train model → calculate accuracy → done

It demonstrates the broader ML lifecycle:

Train
  ↓
Serialize
  ↓
Deploy
  ↓
Route real traffic
  ↓
Collect predictions
  ↓
Collect real outcomes
  ↓
Evaluate
  ↓
Compare
  ↓
Promote
  ↓
Backup
  ↓
Rollback if necessary

That is the core idea behind production-oriented MLOps and model lifecycle management.

👨‍💻 Author

Divyanshu Singh Nathawat

Machine Learning / Data Science portfolio project.

Repository:

https://github.com/Divyanshu0Raj/champion-challenger-ml-api
