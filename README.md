🏆 Champion–Challenger ML API

A production-style Champion–Challenger machine learning deployment system that safely tests a new ML model against an existing production model using a 90/10 traffic split.

The system uses FastAPI for serving predictions, MySQL for experiment and prediction logging, scikit-learn for model evaluation, and a controlled promotion workflow for replacing the Champion model when the Challenger demonstrates sufficient performance.

📌 Project Overview

In a real ML application, replacing a production model immediately can be risky.

Instead, this project uses the Champion–Challenger pattern:

Champion → the current production model.

Challenger → a new model being tested.

90% of traffic → Champion.

10% of traffic → Challenger.

Every prediction is logged in MySQL.

When the real outcome becomes available, it is linked using the same request_id.

Offline analysis compares Champion and Challenger.

A promotion check determines whether the Challenger is eligible to become the new Champion.

The existing Champion is backed up before promotion.

High-level flow

                         Client
                           |
                           | POST /predict
                           v
                    +--------------+
                    |   FastAPI    |
                    +------+-------+
                           |
                           v
                    +--------------+
                    | TrafficRouter|
                    +------+-------+
                           |
                 +---------+---------+
                 |                   |
                90%                 10%
                 |                   |
                 v                   v
          +------------+       +------------+
          |  Champion  |       | Challenger |
          | Logistic   |       | Random     |
          | Regression |       | Forest     |
          +------+-----+       +------+-----+
                 |                    |
                 +---------+----------+
                           |
                           v
                    +--------------+
                    |    MySQL     |
                    | Prediction   |
                    |    Logs      |
                    +------+-------+
                           |
                           | Later
                           | POST /feedback
                           v
                    +--------------+
                    | Actual       |
                    | Outcome      |
                    +------+-------+
                           |
                           v
                  +-------------------+
                  | Model Evaluation  |
                  +---------+---------+
                            |
                    +-------+-------+
                    |               |
                    v               v
                Champion        Challenger
                Metrics           Metrics
                    |               |
                    +-------+-------+
                            |
                            v
                    Promotion Check
                            |
                            v
                    Challenger wins?
                       /        \
                     NO          YES
                     |            |
                     v            v
                 Keep old     Backup old
                 Champion     Champion
                                  |
                                  v
                         Challenger becomes
                             Champion

🎯 What This Project Demonstrates

This project demonstrates practical concepts used in ML deployment and MLOps:

Machine learning model serving

REST API development

FastAPI

90/10 A/B testing

Champion–Challenger model evaluation

Production prediction logging

MySQL persistence

Feedback/outcome tracking

Offline model evaluation

Model performance comparison

Model promotion

Model backup and rollback

Model reloading

Experiment tracking

Separation of application logic and ML logic

🧠 Champion–Challenger Concept

Suppose the current production model is a Logistic Regression model:

Champion
Logistic Regression
Accuracy = 91%

You train a new Random Forest model:

Challenger
Random Forest
Accuracy = 93%

Instead of immediately replacing the production model, the system sends:

90% → Champion
10% → Challenger

After enough real-world outcomes have been collected, the system compares their performance.

If the Challenger consistently performs better and satisfies the configured promotion requirements, it can become the new Champion.

🏗️ Project Structure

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
│   ├── services/
│   │   ├── predictor.py
│   │   ├── logger.py
│   │   ├── evaluator.py
│   │   └── model_manager.py
│   │
│   ├── models/
│   │   ├── champion_model.pkl
│   │   ├── challenger_model.pkl
│   │   └── backups/
│   │
│   └── logs/
│
├── analyze_results.py
├── test_50_requests.py
├── requirements.txt
├── .gitignore
└── README.md

📂 File-by-File Explanation

app/main.py

The main entry point of the FastAPI application.

It defines the API endpoints and connects the different services together.

Responsibilities

Start the FastAPI application

Receive prediction requests

Generate unique request_id

Generate timestamps

Ask the traffic router which model should receive the request

Run the selected model

Save the prediction to MySQL

Return the prediction to the client

Receive actual outcomes

Trigger model metric evaluation

Check model promotion eligibility

Promote the Challenger

Main endpoints

GET  /
GET  /health
GET  /experiment
GET  /metrics
GET  /promotion-check

POST /predict
POST /feedback
POST /promote

app/core/config.py

Stores configurable experiment settings.

Example:

CHALLENGER_TRAFFIC_PERCENT = 0.10

EXPERIMENT_ID = "experiment-001"

MIN_EVALUATION_SAMPLES = 100

MIN_ACCURACY_IMPROVEMENT = 0.01

What these values mean

CHALLENGER_TRAFFIC_PERCENT
        ↓
10% of traffic goes to Challenger


EXPERIMENT_ID
        ↓
Identifies the experiment


MIN_EVALUATION_SAMPLES
        ↓
Minimum Challenger feedback required


MIN_ACCURACY_IMPROVEMENT
        ↓
Required Challenger improvement
before promotion

Keeping these values in config.py means experiment settings can be changed without modifying the core prediction logic.

app/core/router.py

Contains the 90/10 traffic-routing logic.

Conceptually:

random_value = random.random()

if random_value < 0.10:
    return "challenger"

return "champion"

Therefore:

0.00 – 0.09 → Challenger
0.10 – 0.99 → Champion

Because the selection is random, 50 requests will not necessarily produce exactly 45 Champion and 5 Challenger requests.

For a larger number of requests, the observed percentage should generally move closer to the configured 90/10 distribution.

app/core/schema.py

Contains Pydantic models used to validate API requests and responses.

PredictRequest

Represents applicant information:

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

Used when the actual outcome becomes known:

{
  "request_id": "...",
  "actual_outcome": "approved"
}

app/services/predictor.py

Responsible for loading and running the ML models.

The predictor:

Loads champion_model.pkl

Loads challenger_model.pkl

Converts incoming features into a Pandas DataFrame

Runs .predict()

Runs .predict_proba()

Returns the prediction and probability

Models are loaded once when the application starts.

The predictor also contains a reload capability so models can be loaded again after promotion.

app/services/logger.py

Responsible for storing prediction information in MySQL.

It separates database logging from the FastAPI application.

This makes it easier to change the storage layer later without rewriting the API.

Information logged

request_id
experiment_id
timestamp
model_used
input_features
prediction
probability
actual_outcome

The actual outcome remains NULL until feedback is received.

app/services/evaluator.py

Responsible for calculating model performance.

It reads evaluated predictions from MySQL and calculates:

Accuracy

Precision

Recall

F1 Score

Number of samples

Correct predictions

Incorrect predictions

The evaluation is performed separately for:

Champion

and

Challenger

app/services/model_manager.py

Responsible for model lifecycle management.

It handles:

Promotion eligibility

Champion backup

Challenger promotion

Rollback

Model file management

Before promotion:

Champion
   ↓
Backup

Then:

Challenger
   ↓
champion_model.pkl

The predictor can then reload the models.

app/models/champion_model.pkl

The current production model.

Example:

Logistic Regression

This model receives approximately 90% of production traffic.

app/models/challenger_model.pkl

The new model currently being tested.

Example:

Random Forest

This model receives approximately 10% of production traffic.

app/models/backups/

Contains backups of previous Champion models.

This is important because promotion should not destroy the previous production model.

Example:

backups/
├── champion_20260828_103000.pkl
├── champion_20260830_151200.pkl
└── champion_20260902_091500.pkl

These backups can be used for rollback.

app/logs/

Reserved for application logs if local file logging is added later.

Prediction data itself is stored in MySQL.

analyze_results.py

Standalone offline analysis script.

Unlike main.py, this file is not part of the live API.

It reads prediction outcomes from MySQL and produces a model comparison report.

Example:

CHAMPION-CHALLENGER EXPERIMENT REPORT

Metric                  Champion    Challenger
------------------------------------------------
Samples                     450          50
Correct                     414          48
Incorrect                    36           2
Accuracy %                 92.00%       96.00%
Precision %                93.10%       96.80%
Recall %                   90.90%       95.20%
F1 Score %                 92.00%       96.00%

It is useful for manually inspecting an experiment before promotion.

test_50_requests.py

A test/experiment script that sends approximately 50 requests to the FastAPI server.

It can be used to demonstrate:

90/10 traffic routing

Request generation

Prediction logging

Request ID tracking

Feedback submission

Experiment completion

Example:

Total requests : 50
Champion       : 45
Challenger     : 5

Champion %     : 90.00%
Challenger %   : 10.00%

The exact split will vary because routing is random.

requirements.txt

Contains the Python dependencies required by the project.

Typical dependencies include:

fastapi
uvicorn
pydantic
pandas
numpy
scikit-learn
joblib
mysql-connector-python
requests

Install them with:

pip install -r requirements.txt

.gitignore

Prevents unnecessary or sensitive files from being committed to Git.

Typical ignored files include:

.venv/
__pycache__/
.env
*.log
*.db
backups/
.ipynb_checkpoints/

Never commit real passwords, API keys, database credentials, or other secrets.

🗄️ MySQL Database

The project uses MySQL instead of SQLite.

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

🔄 Prediction Lifecycle

Step 1 — Client sends prediction

POST /predict

Example:

{
  "age": 34,
  "income": 52000,
  "credit_score": 690,
  "existing_loans": 1,
  "employment_years": 4
}

Step 2 — Router selects a model

                 Request
                    |
              Traffic Router
               /          \
             90%          10%
              |             |
              v             v
          Champion      Challenger

Step 3 — Model predicts

The selected model produces:

prediction
probability

For example:

prediction = approved
probability = 0.992

Step 4 — Prediction is saved

MySQL stores:

request_id
experiment_id
timestamp
model_used
input_features
prediction
probability
actual_outcome = NULL

Step 5 — Client receives response

Example:

{
  "request_id": "b3f1c2a4-9e21-4d3e-8a2f-1234567890ab",
  "prediction": "approved",
  "probability": 0.992,
  "model_used": "champion",
  "timestamp": "2026-08-28T10:42:11Z"
}

🔗 Feedback Lifecycle

When the actual business outcome becomes available:

POST /feedback

Example:

{
  "request_id": "b3f1c2a4-9e21-4d3e-8a2f-1234567890ab",
  "actual_outcome": "approved"
}

The database row becomes:

prediction       = approved
actual_outcome   = approved

The model prediction can now be evaluated.

📊 Model Evaluation

Run:

python3 analyze_results.py

The script compares Champion and Challenger using:

Accuracy

Correct predictions / Total predictions

Precision

How reliable positive predictions are.

Recall

How many actual positive cases the model successfully identifies.

F1 Score

A combined measure of precision and recall.

🚦 Promotion Workflow

The Challenger should not be promoted simply because it has a higher accuracy.

The system checks:

1. Does Challenger have enough evaluated samples?
                    |
                    v
2. Are both model metrics available?
                    |
                    v
3. Is Challenger sufficiently better?
                    |
                    v
4. If yes → backup Champion
                    |
                    v
5. Promote Challenger
                    |
                    v
6. Reload models

Example configuration:

MIN_EVALUATION_SAMPLES = 100

MIN_ACCURACY_IMPROVEMENT = 0.01

This means the Challenger needs at least 100 evaluated samples and approximately a 1 percentage-point accuracy improvement under the current simple promotion rule.

For a real production system, statistical significance and confidence intervals should also be considered.

🔙 Rollback

If the newly promoted model causes problems, the previous Champion can be restored from:

app/models/backups/

Conceptually:

New Champion
     |
     | problem detected
     v
Rollback
     |
     v
Previous Champion

This is important because production ML systems should have a recovery path.

🚀 Installation

1. Clone the repository

git clone https://github.com/YOUR_USERNAME/champion-challenger-ml-api.git

cd champion-challenger-ml-api

2. Create a virtual environment

python3 -m venv .venv

Activate it:

source .venv/bin/activate

3. Install dependencies

pip install -r requirements.txt

🗄️ Configure MySQL

Create:

champion_challenger

database and the predictions table described above.

Configure your local MySQL credentials in the application's configuration.

For a production environment, credentials should be provided through environment variables or a secret-management system rather than hardcoded.

▶️ Run the FastAPI Application

From the project root:

uvicorn app.main:app --reload

The API will normally be available at:

http://127.0.0.1:8006

FastAPI interactive documentation:

http://127.0.0.1:8006/docs

🧪 Test the API

Health check

GET /health

Expected:

{
  "status": "healthy"
}

Prediction

POST /predict

Example:

{
  "age": 34,
  "income": 52000,
  "credit_score": 690,
  "existing_loans": 1,
  "employment_years": 4
}

Feedback

Use the request_id returned by /predict.

POST /feedback

Example:

{
  "request_id": "YOUR_REQUEST_ID",
  "actual_outcome": "approved"
}

🧪 Run a 50-Request Experiment

With FastAPI running:

python3 test_50_requests.py

This sends approximately 50 requests through the API.

You can then inspect the distribution:

SELECT
    model_used,
    COUNT(*) AS total_predictions
FROM predictions
GROUP BY model_used;

And calculate observed traffic percentages:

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

📈 Analyze the Experiment

Run:

python3 analyze_results.py

This retrieves evaluated predictions from MySQL and compares the models.

🔍 Check Promotion Eligibility

Use:

GET /promotion-check

The endpoint checks whether the Challenger satisfies the configured promotion requirements.

🚀 Promote the Challenger

If the Challenger is eligible:

POST /promote

The promotion workflow:

Current Champion
       |
       v
Create backup
       |
       v
Challenger
       |
       v
champion_model.pkl
       |
       v
Reload models

⚠️ Important Experimental Limitation

A 90/10 experiment means the two models do not receive equal traffic.

For example, after 1,000 requests:

Champion       ≈ 900
Challenger     ≈ 100

Therefore the Challenger may take longer to collect enough feedback.

The 90/10 approach is useful when the goal is safe exposure of a new model to a small percentage of real traffic.

For a pure scientific comparison where both models should see exactly the same inputs, a shadow-evaluation architecture can be more appropriate.

🌍 Where Can This Architecture Be Used?

The Champion–Challenger pattern can be applied anywhere an ML model makes production decisions and a newer model needs to be tested safely.

💳 Financial Services

Examples:

Loan approval

Credit-risk prediction

Default prediction

Fraud detection

Example:

Champion → existing credit-risk model
Challenger → new credit-risk model

🛒 E-commerce

Examples:

Product recommendations

Customer purchase prediction

Search ranking

Customer segmentation

Example:

Champion → existing recommendation model
Challenger → improved recommendation model

🎬 Media & Streaming

Examples:

Movie recommendations

Content ranking

Personalized feeds

User engagement prediction

📢 Advertising

Examples:

Click-through-rate prediction

Conversion prediction

Ad ranking

Audience targeting

🏭 Manufacturing

Examples:

Predictive maintenance

Equipment failure prediction

Quality inspection

Anomaly detection

🏥 Healthcare

Potential applications include:

Risk prediction

Patient outcome prediction

Medical workflow prioritization

Healthcare deployments require additional validation, safety controls, privacy protections, and regulatory compliance.

🚚 Logistics

Examples:

Delivery-time prediction

Route optimization

Demand forecasting

Fleet maintenance prediction

🛡️ Production Improvements

This project is intentionally a production-style learning implementation.

A larger production system would typically add:

Authentication and authorization

HTTPS

Environment-based configuration

Secret management

Database connection pooling

Structured logging

Monitoring

Alerting

Model versioning

Model registry

Statistical significance testing

Confidence intervals

Automated rollback

Data drift monitoring

Feature drift monitoring

Prediction drift monitoring

Latency monitoring

Error-rate monitoring

CI/CD

Docker

Kubernetes

Cloud deployment

🔮 Future Improvements

Potential next steps:

☐ Dockerize the API

☐ Add model versioning

☐ Add statistical significance testing

☐ Add confidence intervals

☐ Add automated rollback

☐ Add MLflow model registry

☐ Add Prometheus monitoring

☐ Add Grafana dashboard

☐ Add CI/CD with GitHub Actions

☐ Add authentication

☐ Add production secret management

☐ Add model/data drift monitoring

☐ Deploy to cloud infrastructure

🧰 Technology Stack

Technology

Purpose

Python

Main programming language

FastAPI

REST API and model serving

Pydantic

Request/response validation

Scikit-learn

Machine learning and evaluation

Pandas

Feature preparation

Joblib

Model serialization/loading

MySQL

Prediction and experiment storage

Uvicorn

ASGI server

Requests

API testing

🎓 Learning Objectives

By completing this project, you practice:

Training ML models

Saving ML model artifacts

Loading models into an API

Building REST endpoints

Validating input data

Routing production traffic

Logging predictions

Linking predictions to real outcomes

Evaluating production model performance

Comparing Champion and Challenger models

Managing model versions

Promoting a new model

Backing up the previous production model

Rolling back when necessary

📌 Project Status

Current implementation:

✅ FastAPI API

✅ Champion model

✅ Challenger model

✅ 90/10 traffic routing

✅ MySQL logging

✅ Request ID tracking

✅ Feedback endpoint

✅ Experiment ID

✅ Offline evaluation

✅ Promotion eligibility checks

✅ Champion backup

✅ Model reload

🚧 Automated statistical significance

🚧 Automated rollback

🚧 Model registry

🚧 Monitoring dashboard

🚧 Cloud deployment

⭐ Why This Project Matters

A machine learning model is not finished when training reaches a high accuracy score.

A production ML system also needs to answer:

How do we deploy the model?
        ↓
How do we test a new model safely?
        ↓
How do we monitor real-world performance?
        ↓
How do we compare models?
        ↓
How do we promote a better model?
        ↓
How do we roll back if something goes wrong?

This project demonstrates that complete lifecycle:

Train
  ↓
Deploy
  ↓
Experiment
  ↓
Collect Outcomes
  ↓
Evaluate
  ↓
Promote
  ↓
Monitor
  ↓
Rollback if necessary

👨‍💻 Author

Divyanshu Singh Nathawat

Built as a practical Machine Learning / MLOps portfolio project demonstrating production-oriented model deployment and Champion–Challenger experimentation.