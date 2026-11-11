import os
import sys
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report, accuracy_score, f1_score, precision_score, recall_score, confusion_matrix

from ml.multilingual_preprocessing import normalize_multilingual_text, detect_language

def train_and_evaluate():
    print("=" * 80)
    print("CIVICRESOLVE — ADVANCED ML DUAL MODEL CLASSIFIER TRAINING PIPELINE (v3.0)")
    print("=" * 80)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "complaint_training_data.csv")
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Training dataset not found at {data_path}")

    df = pd.read_csv(data_path)
    print(f"Loaded dataset: {len(df)} records across {df['department'].nunique()} departments and {df['priority'].nunique()} priority levels.")

    # Apply multilingual text preprocessing and language detection
    df['clean_text'] = df['text'].apply(normalize_multilingual_text)
    df['detected_lang'] = df['text'].apply(lambda t: detect_language(t)['language'])

    print("\n--- LANGUAGE DISTRIBUTION IN DATASET ---")
    print(df['detected_lang'].value_counts())

    print("\n--- PRIORITY DISTRIBUTION IN DATASET ---")
    print(df['priority'].value_counts())

    X = df['clean_text']
    y_dept = df['department']
    y_prio = df['priority']

    # Stratified Train/Test Split (75% train, 25% validation)
    # Combine dept and prio into composite target for balanced stratification
    strat_key = df['department'] + "_" + df['priority']
    X_train, X_test, y_dept_train, y_dept_test, y_prio_train, y_prio_test, idx_train, idx_test = train_test_split(
        X, y_dept, y_prio, df.index, test_size=0.25, random_state=42, stratify=strat_key
    )

    df_test = df.loc[idx_test].copy()

    print(f"\nTrain set: {len(X_train)} samples | Validation set: {len(X_test)} samples")

    # Feature Extractor: Word n-grams (1, 3) + Character n-grams (2, 6)
    features = FeatureUnion([
        ('word_tfidf', TfidfVectorizer(
            ngram_range=(1, 3),
            max_features=10000,
            sublinear_tf=True
        )),
        ('char_tfidf', TfidfVectorizer(
            analyzer='char_wb',
            ngram_range=(2, 6),
            max_features=15000,
            sublinear_tf=True
        ))
    ])

    # =========================================================================
    # 1. DEPARTMENT CLASSIFIER MODEL
    # =========================================================================
    print("\n" + "=" * 50)
    print("1. TRAINING DEPARTMENT CLASSIFIER")
    print("=" * 50)

    dept_models = {
        "LogisticRegression": Pipeline([
            ('features', features),
            ('clf', LogisticRegression(C=5.0, max_iter=1000, random_state=42))
        ]),
        "LinearSVM": Pipeline([
            ('features', features),
            ('clf', CalibratedClassifierCV(LinearSVC(C=1.0, max_iter=2000, random_state=42)))
        ])
    }

    best_dept_name = None
    best_dept_pipeline = None
    best_dept_acc = -1.0
    best_dept_f1 = -1.0

    for name, pipeline in dept_models.items():
        pipeline.fit(X_train, y_dept_train)
        preds = pipeline.predict(X_test)
        acc = accuracy_score(y_dept_test, preds)
        f1 = f1_score(y_dept_test, preds, average='macro')
        print(f"[{name}] Department Accuracy: {acc * 100:.2f}% | Macro F1-Score: {f1 * 100:.2f}%")

        if acc > best_dept_acc or (acc == best_dept_acc and f1 > best_dept_f1):
            best_dept_acc = acc
            best_dept_f1 = f1
            best_dept_name = name
            best_dept_pipeline = pipeline

    print(f"\nSELECTED DEPARTMENT MODEL: {best_dept_name} (Accuracy: {best_dept_acc * 100:.2f}%)")
    assert best_dept_pipeline is not None

    # Fit best dept model for detailed test evaluation
    best_dept_pipeline.fit(X_train, y_dept_train)
    y_dept_pred = best_dept_pipeline.predict(X_test)
    df_test['pred_dept'] = y_dept_pred

    print("\n--- PER-DEPARTMENT EVALUATION REPORT ---")
    dept_report_str = classification_report(y_dept_test, y_dept_pred, digits=4)
    print(dept_report_str)

    # Department Language-wise Accuracy
    dept_lang_acc = {}
    for lang, group in df_test.groupby('detected_lang'):
        acc = accuracy_score(group['department'], group['pred_dept'])
        dept_lang_acc[lang] = float(round(acc * 100, 2))

    dept_labels = sorted(y_dept.unique())
    dept_cm = confusion_matrix(y_dept_test, y_dept_pred, labels=dept_labels)
    print("\n--- DEPARTMENT CONFUSION MATRIX ---")
    print(pd.DataFrame(dept_cm, index=dept_labels, columns=dept_labels))

    # =========================================================================
    # 2. PRIORITY CLASSIFIER MODEL (SEVERITY-BASED)
    # =========================================================================
    print("\n" + "=" * 50)
    print("2. TRAINING SEVERITY PRIORITY CLASSIFIER")
    print("=" * 50)

    prio_models = {
        "LogisticRegression": Pipeline([
            ('features', features),
            ('clf', LogisticRegression(C=5.0, max_iter=1000, random_state=42))
        ]),
        "LinearSVM": Pipeline([
            ('features', features),
            ('clf', CalibratedClassifierCV(LinearSVC(C=1.0, max_iter=2000, random_state=42)))
        ])
    }

    best_prio_name = None
    best_prio_pipeline = None
    best_prio_acc = -1.0
    best_prio_f1 = -1.0

    for name, pipeline in prio_models.items():
        pipeline.fit(X_train, y_prio_train)
        preds = pipeline.predict(X_test)
        acc = accuracy_score(y_prio_test, preds)
        f1 = f1_score(y_prio_test, preds, average='macro')
        print(f"[{name}] Priority Accuracy: {acc * 100:.2f}% | Macro F1-Score: {f1 * 100:.2f}%")

        if acc > best_prio_acc or (acc == best_prio_acc and f1 > best_prio_f1):
            best_prio_acc = acc
            best_prio_f1 = f1
            best_prio_name = name
            best_prio_pipeline = pipeline

    print(f"\nSELECTED PRIORITY MODEL: {best_prio_name} (Accuracy: {best_prio_acc * 100:.2f}%)")
    assert best_prio_pipeline is not None

    # Fit best prio model for detailed test evaluation
    best_prio_pipeline.fit(X_train, y_prio_train)
    y_prio_pred = best_prio_pipeline.predict(X_test)
    df_test['pred_prio'] = y_prio_pred

    print("\n--- PER-PRIORITY EVALUATION REPORT ---")
    prio_report_str = classification_report(y_prio_test, y_prio_pred, digits=4)
    print(prio_report_str)

    # Priority Language-wise Accuracy
    prio_lang_acc = {}
    for lang, group in df_test.groupby('detected_lang'):
        acc = accuracy_score(group['priority'], group['pred_prio'])
        prio_lang_acc[lang] = float(round(acc * 100, 2))

    prio_labels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    prio_cm = confusion_matrix(y_prio_test, y_prio_pred, labels=prio_labels)
    print("\n--- PRIORITY CONFUSION MATRIX ---")
    print(pd.DataFrame(prio_cm, index=prio_labels, columns=prio_labels))

    # =========================================================================
    # 3. SAVE FINAL DEPLOYMENT MODELS & METADATA
    # =========================================================================
    print("\n" + "=" * 50)
    print("3. SAVING TRAINED ARTIFACTS")
    print("=" * 50)

    # Fit both models on 100% of full dataset
    print("Fitting Department model on 100% of dataset...")
    best_dept_pipeline.fit(X, y_dept)

    print("Fitting Priority model on 100% of dataset...")
    best_prio_pipeline.fit(X, y_prio)

    # Save artifacts
    dept_model_path = os.path.join(models_dir, "department_classifier.joblib")
    prio_model_path = os.path.join(models_dir, "priority_classifier.joblib")

    joblib.dump(best_dept_pipeline, dept_model_path)
    joblib.dump(best_prio_pipeline, prio_model_path)

    print(f"Saved Department Classifier to: {dept_model_path}")
    print(f"Saved Priority Classifier to: {prio_model_path}")

    # Compute overall test metrics for metadata
    dept_macro_precision = float(round(precision_score(y_dept_test, y_dept_pred, average='macro') * 100, 2))
    dept_macro_recall = float(round(recall_score(y_dept_test, y_dept_pred, average='macro') * 100, 2))
    
    prio_macro_precision = float(round(precision_score(y_prio_test, y_prio_pred, average='macro') * 100, 2))
    prio_macro_recall = float(round(recall_score(y_prio_test, y_prio_pred, average='macro') * 100, 2))

    metadata = {
        "model_version": "3.0",
        "dataset_version": "3.0",
        "training_date": datetime.now().isoformat(),
        "total_training_samples": len(df),
        "validation_samples": len(X_test),
        "department_model": {
            "model_type": best_dept_name,
            "accuracy": float(round(best_dept_acc * 100, 2)),
            "macro_precision": dept_macro_precision,
            "macro_recall": dept_macro_recall,
            "macro_f1": float(round(best_dept_f1 * 100, 2)),
            "language_accuracy": dept_lang_acc,
            "confusion_matrix": dept_cm.tolist(),
            "labels": dept_labels
        },
        "priority_model": {
            "model_type": best_prio_name,
            "accuracy": float(round(best_prio_acc * 100, 2)),
            "macro_precision": prio_macro_precision,
            "macro_recall": prio_macro_recall,
            "macro_f1": float(round(best_prio_f1 * 100, 2)),
            "language_accuracy": prio_lang_acc,
            "confusion_matrix": prio_cm.tolist(),
            "labels": prio_labels
        },
        "languages": list(df['detected_lang'].unique()),
        "dataset_notice": "CivicResolve Multi-Task Multilingual Training Dataset (1,716 realistic records)"
    }

    metadata_path = os.path.join(models_dir, "model_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    print(f"Saved Metadata artifact to: {metadata_path}")
    print("=" * 80)

if __name__ == "__main__":
    train_and_evaluate()
