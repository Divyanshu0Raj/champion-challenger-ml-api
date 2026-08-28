import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,recall_score,precision_score,classification_report
import joblib


np.random.seed(42)

N = 5000

data = pd.DataFrame({
    "age": np.random.randint(21, 65, N),
    "income": np.random.randint(20000, 150000, N),
    "credit_score": np.random.randint(500, 850, N),
    "existing_loans": np.random.randint(0, 5, N),
    "employment_years": np.random.randint(0, 25, N),
})

score = (
    0.00002 * data["income"]
    + 0.01 * data["credit_score"]
    + 0.05 * data["employment_years"]
    - 0.20 * data["existing_loans"]
    + 0.01 * data["age"]
)

noise = np.random.normal(0, 0.5, N)

score = score + noise

data["approved"] = (score > 7.0).astype(int)

X = data.drop(columns=["approved"])
y = data["approved"]

x_train, x_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42,stratify=y)

champion=LogisticRegression(max_iter=1000)
champion.fit(x_train,y_train)

challenger=RandomForestClassifier(n_estimators=100, random_state=42)
challenger.fit(x_train,y_train)

champion_pred=champion.predict(x_test)
challenger_pred=challenger.predict(x_test)

champion_accuracy=accuracy_score(y_test,champion_pred)
challenger_accuracy=accuracy_score(y_test,challenger_pred)

champion_precision = precision_score(
    y_test,
    champion_pred
)

challenger_precision = precision_score(
    y_test,
    challenger_pred
)

champion_recall = recall_score(
    y_test,
    champion_pred
)

challenger_recall = recall_score(
    y_test,
    challenger_pred
)


print("\nChampion")
print("Accuracy :", champion_accuracy)
print("Precision:", champion_precision)
print("Recall   :", champion_recall)

print("\nChallenger")
print("Accuracy :", challenger_accuracy)
print("Precision:", challenger_precision)
print("Recall   :", challenger_recall)


print("\n===== CHAMPION =====")
print(
    classification_report(
        y_test,
        champion_pred
    )
)

print("\n===== CHALLENGER =====")
print(
    classification_report(
        y_test,
        challenger_pred
    )
)


joblib.dump(
    champion,
    "app/models/champion_model.pkl"
)

joblib.dump(
    challenger,
    "app/models/challenger_model.pkl"
)

print("\nModels saved successfully.")
