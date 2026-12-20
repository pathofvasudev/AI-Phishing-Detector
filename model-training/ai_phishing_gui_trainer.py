import os
import time
import joblib
import threading
import warnings
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import tkinter as tk

from tkinter import filedialog, messagebox, ttk
from sklearn.model_selection import train_test_split
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import *

warnings.filterwarnings("ignore")

# =========================================================
# CREATE FOLDERS
# =========================================================

os.makedirs("graphs", exist_ok=True)
os.makedirs("model", exist_ok=True)

# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()
root.title(" Phishing Detection Trainer")
root.geometry("1200x850")
root.configure(bg="#0d1117")

file_path = tk.StringVar()

# =========================================================
# STYLES
# =========================================================

bg = "#0d1117"
card = "#161b22"
green = "#00ff9f"
cyan = "#00e5ff"
white = "#ffffff"
red = "#ff4d6d"

# =========================================================
# FUNCTIONS
# =========================================================

def log(msg):

    logs.insert(tk.END, msg + "\n")
    logs.see(tk.END)
    root.update()

def update_progress(val):

    progress["value"] = val

    percent.config(
        text=f"TRAINING PROGRESS : {val}%"
    )

    root.update()

def browse():

    path = filedialog.askopenfilename(
        filetypes=[("CSV Files", "*.csv")]
    )

    if path:
        file_path.set(path)

# =========================================================
# TRAINING
# =========================================================

def train():

    try:

        if file_path.get() == "":
            messagebox.showerror(
                "Error",
                "Please Select Dataset"
            )
            return

        log("========================================")
        log(" LOADING DATASET ")
        log("========================================")

        update_progress(5)

        data = pd.read_csv(file_path.get())

        log(f"Dataset Loaded : {len(data)} Rows")

        # =====================================================
        # REMOVE TEXT COLUMNS
        # =====================================================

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

        # =====================================================
        # HANDLE MISSING VALUES
        # =====================================================

        data = data.fillna(0)

        update_progress(15)

        log("Missing Values Handled")

        # =====================================================
        # FEATURES
        # =====================================================

        X = data.drop("label", axis=1)
        y = data["label"]

        log(f"Features : {X.shape[1]}")
        log(f"Samples  : {X.shape[0]}")

        update_progress(25)

        # =====================================================
        # SPLIT DATASET
        # =====================================================

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42
        )

        log("Dataset Split Completed")

        update_progress(35)

        # =====================================================
        # HIGH ACCURACY MODEL
        # =====================================================

        model = ExtraTreesClassifier(
            n_estimators=300,
            random_state=42,
            n_jobs=-1
        )

        log("Extra Trees AI Model Created")

        # =====================================================
        # TRAINING ANIMATION
        # =====================================================

        for i in range(36, 75):

            update_progress(i)
            time.sleep(0.03)

        # =====================================================
        # TRAIN MODEL
        # =====================================================

        log("Training AI Model...")

        model.fit(X_train, y_train)

        update_progress(80)

        # =====================================================
        # PREDICTIONS
        # =====================================================

        y_pred = model.predict(X_test)

        acc = accuracy_score(y_test, y_pred)
        pre = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)

        log("========================================")
        log(" MODEL PERFORMANCE ")
        log("========================================")

        log(f"Accuracy  : {acc:.4f}")
        log(f"Precision : {pre:.4f}")
        log(f"Recall    : {rec:.4f}")
        log(f"F1 Score  : {f1:.4f}")

        update_progress(85)

        # =====================================================
        # SAVE MODEL
        # =====================================================

        joblib.dump(
            model,
            "model/phishing_model.pkl"
        )

        log("AI Model Saved Successfully")

        # =====================================================
        # GRAPH 1 - PERFORMANCE
        # =====================================================

        plt.figure(figsize=(8,5))

        plt.bar(
            ["Accuracy","Precision","Recall","F1"],
            [acc,pre,rec,f1]
        )

        plt.ylim(0,1)
        plt.title("AI Model Performance")

        plt.savefig(
            "graphs/1_model_performance.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 2 - CONFUSION MATRIX
        # =====================================================

        plt.figure(figsize=(7,6))

        sns.heatmap(
            confusion_matrix(y_test,y_pred),
            annot=True,
            fmt='d',
            cmap='Greens'
        )

        plt.title("Confusion Matrix")

        plt.savefig(
            "graphs/2_confusion_matrix.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 3 - FEATURE IMPORTANCE
        # =====================================================

        importance = model.feature_importances_

        feat_df = pd.DataFrame({
            "Feature": X.columns,
            "Importance": importance
        })

        feat_df = feat_df.sort_values(
            by="Importance",
            ascending=True
        )

        plt.figure(figsize=(14,12))

        plt.barh(
            feat_df["Feature"],
            feat_df["Importance"]
        )

        plt.title("Feature Importance")

        plt.savefig(
            "graphs/3_feature_importance.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 4 - ROC CURVE
        # =====================================================

        probs = model.predict_proba(X_test)[:,1]

        fpr, tpr, _ = roc_curve(y_test, probs)

        roc_auc = auc(fpr, tpr)

        plt.figure(figsize=(8,6))

        plt.plot(
            fpr,
            tpr,
            label=f"AUC = {roc_auc:.2f}"
        )

        plt.plot([0,1],[0,1],'--')

        plt.legend()

        plt.title("ROC Curve")

        plt.savefig(
            "graphs/4_roc_curve.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 5 - CLASS DISTRIBUTION
        # =====================================================

        plt.figure(figsize=(6,5))

        data["label"].value_counts().plot(kind='bar')

        plt.title("Class Distribution")

        plt.savefig(
            "graphs/5_class_distribution.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 6 - URL LENGTH
        # =====================================================

        if "URLLength" in data.columns:

            plt.figure(figsize=(8,5))

            plt.hist(
                data["URLLength"],
                bins=40
            )

            plt.title("URL Length Distribution")

            plt.savefig(
                "graphs/6_url_length_distribution.png"
            )

            plt.close()

        # =====================================================
        # GRAPH 7 - CORRELATION HEATMAP
        # =====================================================

        plt.figure(figsize=(20,16))

        sns.heatmap(
            data.corr(),
            cmap="coolwarm"
        )

        plt.title("Feature Correlation")

        plt.savefig(
            "graphs/7_correlation_heatmap.png"
        )

        plt.close()

        # =====================================================
        # GRAPH 8 - HTTPS DISTRIBUTION
        # =====================================================

        if "IsHTTPS" in data.columns:

            plt.figure(figsize=(6,5))

            data["IsHTTPS"].value_counts().plot(kind='bar')

            plt.title("HTTPS Distribution")

            plt.savefig(
                "graphs/8_https_distribution.png"
            )

            plt.close()

        # =====================================================
        # GRAPH 9 - OBFUSCATION
        # =====================================================

        if "HasObfuscation" in data.columns:

            plt.figure(figsize=(6,5))

            data["HasObfuscation"].value_counts().plot(kind='bar')

            plt.title("Obfuscation Distribution")

            plt.savefig(
                "graphs/9_obfuscation_distribution.png"
            )

            plt.close()

        # =====================================================
        # GRAPH 10 - PASSWORD FIELD
        # =====================================================

        if "HasPasswordField" in data.columns:

            plt.figure(figsize=(6,5))

            data["HasPasswordField"].value_counts().plot(kind='bar')

            plt.title("Password Field Distribution")

            plt.savefig(
                "graphs/10_password_field_distribution.png"
            )

            plt.close()

        update_progress(100)

        log("========================================")
        log(" TRAINING COMPLETED SUCCESSFULLY ")
        log("========================================")

        log("Graphs Saved in graphs/")
        log("Model Saved in model/")

        messagebox.showinfo(
            "Success",
            "AI Training Completed Successfully"
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            str(e)
        )

# =========================================================
# START THREAD
# =========================================================

def start_training():

    threading.Thread(
        target=train
    ).start()

# =========================================================
# HEADER
# =========================================================

header = tk.Frame(
    root,
    bg=card,
    height=120
)

header.pack(fill="x")

title = tk.Label(
    header,
    text="",
    font=("Consolas", 32, "bold"),
    bg=card,
    fg=green
)

title.pack(pady=10)

subtitle = tk.Label(
    header,
    text="Advanced AI-Based Phishing URL Detection Trainer",
    font=("Arial", 14),
    bg=card,
    fg=white
)

subtitle.pack()

# =========================================================
# FILE SECTION
# =========================================================

file_frame = tk.Frame(
    root,
    bg=bg
)

file_frame.pack(pady=25)

entry = tk.Entry(
    file_frame,
    textvariable=file_path,
    width=75,
    font=("Arial", 12),
    bg="#21262d",
    fg=white,
    insertbackground=white
)

entry.pack(side="left", padx=10)

browse_btn = tk.Button(
    file_frame,
    text="Browse Dataset",
    command=browse,
    font=("Arial", 12, "bold"),
    bg=cyan,
    fg="black",
    padx=15
)

browse_btn.pack(side="left")

# =========================================================
# PROGRESS
# =========================================================

percent = tk.Label(
    root,
    text="TRAINING PROGRESS : 0%",
    font=("Consolas", 14, "bold"),
    bg=bg,
    fg=green
)

percent.pack(pady=15)

style = ttk.Style()
style.theme_use('default')

style.configure(
    "green.Horizontal.TProgressbar",
    troughcolor='#21262d',
    background=green,
    thickness=25
)

progress = ttk.Progressbar(
    root,
    style="green.Horizontal.TProgressbar",
    orient="horizontal",
    length=900,
    mode="determinate"
)

progress.pack()

# =========================================================
# START BUTTON
# =========================================================

start_btn = tk.Button(
    root,
    text="START AI TRAINING",
    command=start_training,
    font=("Consolas", 16, "bold"),
    bg=green,
    fg="black",
    width=25,
    height=2
)

start_btn.pack(pady=25)

# =========================================================
# LOG BOX
# =========================================================

log_frame = tk.Frame(
    root,
    bg=card,
    bd=2,
    relief="ridge"
)

log_frame.pack(padx=20, pady=10, fill="both", expand=True)

logs = tk.Text(
    log_frame,
    bg="#010409",
    fg=green,
    font=("Consolas", 11),
    insertbackground=white,
    bd=0
)

logs.pack(fill="both", expand=True)

# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    root,
    text=" © Advanced Cybersecurity Research Project",
    font=("Arial", 10),
    bg=bg,
    fg=white
)

footer.pack(pady=10)

# =========================================================
# RUN
# =========================================================

root.mainloop()
