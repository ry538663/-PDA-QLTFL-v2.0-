# PDA-QLTFL: AI-Powered Zero Trust IIoT Authentication System

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/dashboard-flask-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Research: IIoT Security](https://img.shields.io/badge/Research-IIoT%20Security-red.svg)](https://ieee-dataport.org/documents/x-iiotid-connectivity-and-device-agnostic-intrusion-dataset-industrial-internet-things)

A high-fidelity research prototype implementation based on the paper: 
> **"Personalized device authentication scheme using Q-learning-based decision-making with the aid of transfer fuzzy learning for IIoT devices in zero trust network (PDA-QLTFL)"**

---

## 🚀 Overview
PDA-QLTFL is a comprehensive security framework for Industrial IoT (IIoT) devices operating within a **Zero Trust Architecture (ZTA)**. It integrates advanced cryptographic primitives with intelligent decision-making models to provide adaptive, real-time device authentication.

### 🌟 Key Features
- **MPC-SP Cryptography**: Implementation of Miyaguchi–Preneel Hashing and Substitution–Permutation (SP) Encryption for secure data transit.
- **Transfer Fuzzy Learning (TFL)**: Intelligent trust scoring with a 5-level fuzzy classification system (PT, GT, S, GD, PD).
- **Q-Learning Decision Engine**: An autonomous Reinforcement Learning agent that optimizes authentication policies based on real-time rewards.
- **Real-Time Dashboard**: A premium, SocketIO-powered monitoring interface with live attack simulation and research analytics.

---

## 🏗 System Architecture
```mermaid
graph TD
    subgraph "IIoT Device Layer"
    A[IIoT Device] --> B[Data Acquisition]
    end
    
    subgraph "Security Layer (MPC-SP)"
    B --> C[Miyaguchi-Preneel Hashing]
    B --> D[SPN Encryption]
    end
    
    subgraph "AI Decision Engine"
    C & D --> E[Device Profiling]
    E --> F[Transfer Fuzzy Learning]
    F --> G[Q-Learning Agent]
    end
    
    subgraph "Zero Trust Enforcement"
    G --> H[Authentication Engine]
    H --> I[Zero Trust Policy]
    I --> J[Decision: ALLOW/BLOCK/SUSPICIOUS]
    end
    
    J --> K[Real-time Dashboard]
    K --> L[Research Performance Metrics]
```

---

## 📊 Research Methodology

### 1. Security Logic
The system uses the **Miyaguchi-Preneel** compression function to ensure that any tampering with device data is immediately detected. Confidentiality is enforced via a **Substitution-Permutation Network (SPN)**, ensuring IIoT data remains private during the authentication handshake.

### 2. Trust Evaluation (Fuzzy Logic)
A Transfer Fuzzy Engine evaluates:
- **Trust Score**: Historical reliability of the device.
- **Risk Score**: Immediate anomaly levels.
- **Frequency**: Request patterns to detect flooding.

### 3. Decision Optimization (RL)
The Q-Learning agent uses the state $S = \{Fuzzy\_Score, Risk\_Score\}$ to select the optimal action. It learns to minimize **False Positives (FPR)** while maximizing **Detection Accuracy** through continuous reward feedback.

---

## 🛠 Setup & Installation

### 1. Prerequisites
- Python 3.8+
- Virtual Environment (recommended)

### 2. Installation
```bash
git clone <repository-url>
cd Project-1st
pip install -r requirements.txt
```

### 3. Dataset Configuration
Download the **X-IIoTID** dataset from Kaggle and place the `X-IIoTID.csv` in the `dataset/` directory.
- **Features**: 68 industrial-grade connectivity and device-agnostic features.
- **Link**: [X-IIoTID Kaggle Link](https://www.kaggle.com/datasets/munaalhawawreh/xiiotid-iiot-intrusion-dataset)

### 4. Training the AI
Run the training script to generate research models and performance graphs:
```bash
python3 train.py --size 10k
```

### 5. Launching the Dashboard
Start the real-time monitoring system:
```bash
python3 app.py
```
Access via: **[http://localhost:8080](http://localhost:8080)**

---

## 📈 Performance Visuals
The system automatically generates high-resolution research graphs in the `graphs/` folder:
- `fpr_comparison.png`: False Positive Rate trends.
- `reward_evolution.png`: Q-Learning convergence stability.
- `nat_performance.png`: Latency analysis (Target: < 0.5ms).
- `trust_distribution.png`: Holistic view of device reliability.

---

## 🎓 Academic Credits
This implementation follows the mathematical models and logic outlined in the *PDA-QLTFL* research paper. Designed for PhD/Masters-level presentation, technical defense, and publication demonstration.

---

## 📜 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
