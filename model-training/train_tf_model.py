import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay,
    roc_curve,
    auc,
    precision_recall_curve
)

# =====================================================
# CREATE FOLDERS
# =====================================================

os.makedirs("tf_model", exist_ok=True)
os.makedirs("graphsTF", exist_ok=True)

# =====================================================
# MAIN WINDOW
# =====================================================

root = tk.Tk()

root.title("AI Phishing URL Detection Dashboard")
root.geometry("1200x780")
root.configure(bg="#121212")

root.tk.call('tk', 'scaling', 1.5)

# =====================================================
# COLORS
# =====================================================

BG = "#121212"
CARD = "#1E1E1E"
GREEN = "#00E676"
BLUE = "#2979FF"
GRAY = "#2A2A2A"

# =====================================================
# VARIABLES
# =====================================================

dataset_path = tk.StringVar()

# =====================================================
# TITLE
# =====================================================

title = tk.Label(
    root,
    text="AI PHISHING URL DETECTION SYSTEM",
    bg=BG,
    fg=GREEN,
    font=("Arial", 24, "bold")
)

title.pack(pady=20)

# =====================================================
# TOP FRAME
# =====================================================

top_frame = tk.Frame(root, bg=BG)
top_frame.pack(pady=10)

# =====================================================
# BROWSE DATASET
# =====================================================

def browse_dataset():

    file = filedialog.askopenfilename(
        title="Select CSV Dataset",
        filetypes=[("CSV Files", "*.csv")]
    )

    if file:
        dataset_path.set(file)

# =====================================================
# DATASET ENTRY
# =====================================================

path_entry = tk.Entry(
    top_frame,
    textvariable=dataset_path,
    width=65,
    font=("Arial", 11),
    bg=GRAY,
    fg="white",
    insertbackground="white",
    relief="flat",
    bd=8
)

path_entry.grid(row=0, column=0, padx=10)

# =====================================================
# BROWSE BUTTON
# =====================================================

browse_btn = tk.Button(
    top_frame,
    text="Browse Dataset",
    command=browse_dataset,
    bg=BLUE,
    fg="white",
    activebackground="#1565C0",
    activeforeground="white",
    font=("Arial", 11, "bold"),
    relief="flat",
    bd=0,
    padx=20,
    pady=12,
    cursor="hand2"
)

browse_btn.grid(row=0, column=1, padx=10)

# =====================================================
# START BUTTON
# =====================================================

train_btn = tk.Button(
    root,
    text=" START AI TRAINING ",
    bg=GREEN,
    fg="black",
    activebackground="#00C853",
    activeforeground="black",
    font=("Arial", 14, "bold"),
    relief="flat",
    bd=0,
    padx=40,
    pady=14,
    cursor="hand2"
)

train_btn.pack(pady=15)

# =====================================================
# DASHBOARD
# =====================================================

dashboard = tk.Frame(
    root,
    bg=CARD,
    bd=2,
    relief="ridge"
)

dashboard.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)

dashboard.config(height=350)
dashboard.pack_propagate(False)

# =====================================================
# OUTPUT BOX
# =====================================================

output_box = tk.Text(
    dashboard,
    bg="#000000",
    fg="#00FF00",
    insertbackground="white",
    font=("Consolas", 11),
    relief="flat",
    wrap="word"
)

output_box.pack(
    padx=10,
    pady=10,
    fill="both",
    expand=True
)

# =====================================================
# LOG FUNCTION
# =====================================================

def log(message):

    output_box.insert(
        tk.END,
        message + "\n"
    )

    output_box.see(tk.END)

    root.update_idletasks()

# =====================================================
# PROGRESS BAR
# =====================================================

style = ttk.Style()

style.theme_use("default")

style.configure(
    "TProgressbar",
    thickness=25
)

progress = ttk.Progressbar(
    root,
    orient="horizontal",
    length=950,
    mode="determinate",
    maximum=100
)

progress.pack(pady=10)

# =====================================================
# PROGRESS LABEL
# =====================================================

progress_label = tk.Label(
    root,
    text="Progress : 0%",
    bg=BG,
    fg="white",
    font=("Arial", 12, "bold")
)

progress_label.pack(pady=5)

# =====================================================
# UPDATE PROGRESS
# =====================================================

def update_progress(value, message):

    progress["value"] = value

    progress_label.config(
        text=f"Progress : {value}%"
    )

    log(message)

    root.update_idletasks()

# =====================================================
# GENERATE ALL GRAPHS
# =====================================================

def generate_graphs(
    history_accuracy,
    history_val_accuracy,
    history_loss,
    history_val_loss,
    accuracy,
    precision,
    recall,
    f1,
    cm,
    y_test,
    predictions_prob
):

    # =================================================
    # 1. ACCURACY GRAPH
    # =================================================

    plt.figure(figsize=(7, 5))

    plt.plot(history_accuracy, marker='o')
    plt.plot(history_val_accuracy, marker='o')

    plt.title("Training Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")

    plt.legend([
        "Train Accuracy",
        "Validation Accuracy"
    ])

    plt.grid(True)

    plt.savefig("graphsTF/accuracy_graph.png")
    plt.close()

    # =================================================
    # 2. LOSS GRAPH
    # =================================================

    plt.figure(figsize=(7, 5))

    plt.plot(history_loss, marker='o')
    plt.plot(history_val_loss, marker='o')

    plt.title("Training Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")

    plt.legend([
        "Train Loss",
        "Validation Loss"
    ])

    plt.grid(True)

    plt.savefig("graphsTF/loss_graph.png")
    plt.close()

    # =================================================
    # 3. PERFORMANCE METRICS GRAPH
    # =================================================

    metric_names = [
        "Accuracy",
        "Precision",
        "Recall",
        "F1 Score"
    ]

    metric_values = [
        accuracy,
        precision,
        recall,
        f1
    ]

    plt.figure(figsize=(7, 5))

    plt.bar(
        metric_names,
        metric_values
    )

    plt.ylim(0, 1.18)

    plt.title("Performance Metrics")

    for i, value in enumerate(metric_values):

        plt.text(
            i,
            value + 0.01,
            f"{value:.2f}",
            ha='center'
        )

    plt.savefig("graphsTF/performance_metrics.png")
    plt.close()

    # =================================================
    # 4. CONFUSION MATRIX
    # =================================================

    plt.figure(figsize=(6, 5))

    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm
    )

    disp.plot()

    plt.title("Confusion Matrix")

    plt.savefig("graphsTF/confusion_matrix.png")
    plt.close()

    # =================================================
    # 5. ROC CURVE
    # =================================================

    fpr, tpr, _ = roc_curve(
        y_test,
        predictions_prob
    )

    roc_auc = auc(fpr, tpr)

    plt.figure(figsize=(7, 5))

    plt.plot(
        fpr,
        tpr,
        label=f"AUC = {roc_auc:.2f}"
    )

    plt.plot([0, 1], [0, 1])

    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")

    plt.title("ROC Curve")

    plt.legend()

    plt.grid(True)

    plt.savefig("graphsTF/roc_curve.png")
    plt.close()

    # =================================================
    # 6. PRECISION-RECALL CURVE
    # =================================================

    precision_curve, recall_curve, _ = precision_recall_curve(
        y_test,
        predictions_prob
    )

    plt.figure(figsize=(7, 5))

    plt.plot(
        recall_curve,
        precision_curve
    )

    plt.xlabel("Recall")
    plt.ylabel("Precision")

    plt.title("Precision-Recall Curve")

    plt.grid(True)

    plt.savefig("graphsTF/precision_recall_curve.png")
    plt.close()

    # =================================================
    # 7. PIE CHART
    # =================================================

    labels = [
        "Accuracy",
        "Precision",
        "Recall",
        "F1 Score"
    ]

    values = [
        accuracy,
        precision,
        recall,
        f1
    ]

    plt.figure(figsize=(7, 7))

    plt.pie(
        values,
        labels=labels,
        autopct='%1.1f%%'
    )

    plt.title("Metrics Pie Chart")

    plt.savefig("graphsTF/metrics_pie_chart.png")
    plt.close()

    # =================================================
    # 8. HISTOGRAM OF PREDICTIONS
    # =================================================

    plt.figure(figsize=(7, 5))

    plt.hist(
        predictions_prob,
        bins=20
    )

    plt.title("Prediction Probability Histogram")

    plt.xlabel("Prediction Probability")
    plt.ylabel("Frequency")

    plt.grid(True)

    plt.savefig("graphsTF/prediction_histogram.png")
    plt.close()

# =====================================================
# TRAIN MODEL
# =====================================================

def train_model():

    try:

        file_path = dataset_path.get()

        if file_path == "":

            messagebox.showerror(
                "Error",
                "Please select dataset first"
            )

            return

        # =================================================
        # LOAD DATASET
        # =================================================

        update_progress(5, "Loading Dataset...")

        data = pd.read_csv(file_path)

        log("Dataset Loaded Successfully")
        log(f"Dataset Shape : {data.shape}")

        # =================================================
        # REMOVE TEXT COLUMNS
        # =================================================

        update_progress(15, "Removing Text Columns...")

        drop_cols = [
            "FILENAME",
            "URL",
            "Domain",
            "Title",
            "TLD"
        ]

        data = data.drop(
            columns=[c for c in drop_cols if c in data.columns]
        )

        data = data.fillna(0)

        # =================================================
        # FEATURES & LABELS
        # =================================================

        update_progress(25, "Preparing Features & Labels...")

        X = data.drop("label", axis=1)
        y = data["label"]

        # =================================================
        # NORMALIZATION
        # =================================================

        update_progress(35, "Normalizing Dataset...")

        scaler = StandardScaler()

        X = scaler.fit_transform(X)

        # =================================================
        # SPLIT DATA
        # =================================================

        update_progress(45, "Splitting Dataset...")

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42
        )

        # =================================================
        # BUILD MODEL
        # =================================================

        update_progress(55, "Building AI Model...")

        model = tf.keras.Sequential([

            tf.keras.layers.Input(
                shape=(X_train.shape[1],)
            ),

            tf.keras.layers.Dense(
                128,
                activation='relu'
            ),

            tf.keras.layers.Dropout(0.3),

            tf.keras.layers.Dense(
                64,
                activation='relu'
            ),

            tf.keras.layers.Dropout(0.3),

            tf.keras.layers.Dense(
                32,
                activation='relu'
            ),

            tf.keras.layers.Dense(
                1,
                activation='sigmoid'
            )
        ])

        # =================================================
        # COMPILE MODEL
        # =================================================

        update_progress(65, "Compiling AI Model...")

        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )

        # =================================================
        # TRAIN MODEL
        # =================================================

        update_progress(70, "Training Started...")

        EPOCHS = 10

        history_accuracy = []
        history_val_accuracy = []

        history_loss = []
        history_val_loss = []

        for epoch in range(EPOCHS):

            log(f"Training Epoch {epoch + 1}/{EPOCHS}")

            history = model.fit(
                X_train,
                y_train,
                epochs=1,
                batch_size=32,
                validation_split=0.2,
                verbose=0
            )

            history_accuracy.extend(
                history.history['accuracy']
            )

            history_val_accuracy.extend(
                history.history['val_accuracy']
            )

            history_loss.extend(
                history.history['loss']
            )

            history_val_loss.extend(
                history.history['val_loss']
            )

            percent = 70 + int(
                ((epoch + 1) / EPOCHS) * 15
            )

            update_progress(
                percent,
                f"Epoch {epoch + 1} Completed"
            )

        # =================================================
        # EVALUATION
        # =================================================

        update_progress(90, "Evaluating Model...")

        predictions_prob = model.predict(
            X_test,
            verbose=0
        )

        predictions = (
            predictions_prob > 0.5
        ).astype(int)

        predictions_prob = predictions_prob.flatten()

        # =================================================
        # METRICS
        # =================================================

        accuracy = accuracy_score(
            y_test,
            predictions
        )

        precision = precision_score(
            y_test,
            predictions
        )

        recall = recall_score(
            y_test,
            predictions
        )

        f1 = f1_score(
            y_test,
            predictions
        )

        cm = confusion_matrix(
            y_test,
            predictions
        )

        log("")
        log("=========== RESULTS ===========")

        log(f"Accuracy  : {accuracy:.4f}")
        log(f"Precision : {precision:.4f}")
        log(f"Recall    : {recall:.4f}")
        log(f"F1 Score  : {f1:.4f}")

        # =================================================
        # SAVE MODEL
        # =================================================

        update_progress(94, "Saving AI Model...")

        model.save(
            "tf_model/phishing_tf_model.h5"
        )

        # =================================================
        # GENERATE GRAPHS
        # =================================================

        update_progress(97, "Generating Graphs...")

        generate_graphs(
            history_accuracy,
            history_val_accuracy,
            history_loss,
            history_val_loss,
            accuracy,
            precision,
            recall,
            f1,
            cm,
            y_test,
            predictions_prob
        )

        # =================================================
        # COMPLETE
        # =================================================

        update_progress(
            100,
            "Training Completed Successfully"
        )

        log("")
        log("AI Model Saved Successfully")
        log("Saved Path : tf_model/phishing_tf_model.h5")

        log("")
        log("8 Graphs Saved Successfully")
        log("Folder : graphsTF/")

        messagebox.showinfo(
            "Success",
            "Training & Graph Generation Completed"
        )

    except Exception as e:

        log("")
        log(f"ERROR : {str(e)}")

        messagebox.showerror(
            "Error",
            str(e)
        )

# =====================================================
# START TRAINING
# =====================================================

def start_training():

    thread = threading.Thread(
        target=train_model,
        daemon=True
    )

    thread.start()

# =====================================================
# CONNECT BUTTON
# =====================================================

train_btn.config(
    command=start_training
)

# =====================================================
# FOOTER
# =====================================================

footer = tk.Label(
    root,
    text="TensorFlow Deep Learning Dashboard",
    bg=BG,
    fg="gray",
    font=("Arial", 10)
)

footer.pack(pady=10)

# =====================================================
# RUN APPLICATION
# =====================================================

root.mainloop()
