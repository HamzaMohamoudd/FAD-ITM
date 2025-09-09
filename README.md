# FAD-ITM: Financial Anomaly Detection & Insider Threat Monitor

[![Python Version](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

FAD-ITM is a real-time, microservices-based platform designed to detect anomalous behavior and potential insider threats within a simulated financial trading environment. It leverages a hybrid intelligence engine, combining machine learning with stateful, rule-based analysis to identify sophisticated threat patterns as they happen.

---

## ✨ Features

* **⚡ Real-Time Stream Processing:** Ingests and analyzes financial logs live using an Apache Kafka data pipeline.
* **🧠 Hybrid Intelligence Engine:** Utilizes a pre-trained `IsolationForest` model for unsupervised anomaly detection, combined with a stateful engine that tracks user behavior over time to spot patterns like brute-force attacks.
* **🔬 Simulated XAI:** Provides clear, human-readable explanations for why an alert was triggered, moving beyond "black box" predictions.
* **🚢 Dockerized Microservices:** The entire platform is containerized with Docker and orchestrated with `docker-compose`, ensuring easy, one-command setup and deployment.
* **📊 Interactive Dashboard:** A Streamlit-based command center provides a live feed of alerts, summary metrics, and tools for drilling down into suspicious events.
* **🧪 Full Data Science Lifecycle:** Includes Jupyter notebooks for data exploration, a dedicated script for model training and evaluation, and a testing suite with `pytest`.

---

## 🏛️ Architecture

The platform is built on a decoupled microservices architecture:

1.  **Producer:** A Python script that simulates realistic financial logs (from different user personas) and multi-stage attack scenarios, streaming them into a Kafka topic.
2.  **Detection API:** The core service. It consumes logs from Kafka, performs feature engineering, and applies the hybrid detection logic. Alerts are published to a separate Kafka topic.
3.  **Dashboard:** A Streamlit web application that consumes and displays the alerts in a user-friendly, interactive interface.

```
[Producer] -> [Kafka Topic: 'financial_logs'] -> [Detection API] -> [Kafka Topic: 'alerts'] -> [Dashboard]
```

---

## 🛠️ Tech Stack

* **Backend & Data Science:** Python, Pandas, Scikit-learn
* **Streaming:** Apache Kafka
* **API/Web:** Streamlit
* **Containerization:** Docker, Docker Compose
* **Testing:** Pytest

---

## 🚀 Quickstart

**Prerequisites:**
* Docker & Docker Compose

**1. Clone the repository:**
```bash
git clone [https://github.com/your-username/FAD-ITM.git](https://github.com/your-username/FAD-ITM.git)
cd FAD-ITM
```

**2. Create the environment file:**
Create a `.env` file in the root directory by copying the example. No changes are needed for default local setup.
```bash
cp .env.example .env
```

**3. Launch the platform:**
This command will build the Docker images and start all services.
```bash
docker-compose up --build
```

**4. View the Dashboard:**
Open your web browser and navigate to **http://localhost:8501**. You should see the live dashboard populating with alerts.

---

## 🔬 The Data Science Pipeline

The `IsolationForest` model is not trained on the fly. It is pre-trained using the provided scripts to ensure the real-time API is fast and efficient.

* **Exploration:** The `notebooks/01_Data_Exploration.ipynb` notebook is used for initial analysis and visualization of the simulated data.
* **Training:** The `src/train.py` script generates a clean dataset of "normal" user behavior, performs feature engineering, trains the model, and saves the final artifact to `models/model.joblib`. To retrain the model, run:
    ```bash
    python src/train.py
    ```

---

## ✅ Running Tests

The project includes a suite of tests to ensure code quality and reliability. To run the tests, first install dependencies:
```bash
pip install -r tests/requirements.txt
```
Then, run pytest from the root directory:
```bash
pytest
```
