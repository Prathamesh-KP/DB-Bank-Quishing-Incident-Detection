<div align="center">

# DB Bank

### Quishing-to-Incident Detection Framework

**An explainable banking fraud prototype that brings suspicious messages, QR codes, account activity, and analyst decisions into one investigation.**

`CYBERSECURITY` · `FINTECH` · `MYSQL` · `FLASK` · `ANDROID`

**Incursion 2027** · Firewall Zero · Problem statement **FZ-1**

[The challenge](#-the-challenge) · [How it works](#-how-it-works) · [Get started](#-get-started) · [Demo walkthrough](#-demo-walkthrough) · [Testing](#-testing)

</div>

---

## 🎯 The challenge

An attacker can hide a deceptive link in a QR code inside an email. If the recipient later signs in or makes a payment, the message and account activity may appear as disconnected pieces of evidence. An analyst needs context to investigate them together.

DB Bank builds on an existing net banking and UPI demonstration to explore that investigation. An analyst submits a URL, QR image, or email; the application extracts and scores the URL locally, then presents possible related login and payment events for the selected demo customer.

> **Academic prototype:** This system uses demo credentials and simulated banking data. It is not a production bank, a payment network, or a replacement for a security operations platform.

## 🧭 How it works

```text
  Email (.eml)        QR image         URL
       \                 |              /
        └────── Local extraction ──────┘
                       │
             Explainable URL checks
                       │
          MySQL incident + evidence
                       │
   Customer login and outgoing payments
          matched by customer and time
                       │
       Analyst timeline and decision log
```

The application **does not visit the submitted URL** during extraction or scoring. Related events are candidates based on the selected customer and a 24-hour window; the timeline does not establish that the URL caused a login or payment. URL risk points are separate from the existing SQL transaction fraud score.

## ✨ Features

| Area | What the prototype provides |
|---|---|
| **Email and QR analysis** | Extracts HTTP(S) links from `.eml` text and HTML, and decodes supported QR image attachments or standalone QR images locally. |
| **Explainable URL checks** | Displays points and reasons for structural indicators such as HTTP, numeric IP hosts, user-info in URLs, long hostnames, and suspicious words in hostnames. |
| **Unified incident timeline** | Shows submitted evidence alongside candidate customer logins and outgoing transactions within 24 hours. |
| **Analyst case review** | Records Under Review, Confirmed Suspicious, False Positive, or Closed decisions with notes and an audit history. |
| **Banking fraud engine** | Uses MySQL rules and `analyze_transaction` to score payment activity and generate fraud alerts. |
| **Customer channels** | A Flask net banking portal and an Android UPI demo use the same backend and database. |

Case decisions and payment decisions are separate: recording an incident as suspicious does **not** approve or reject a held transaction.

## 🛠️ Technology

| Layer | Technology |
|---|---|
| Web and API | Python 3, Flask, Jinja templates |
| Database | MySQL 8, InnoDB, parameterized SQL, stored procedures and triggers |
| Email and QR | Python email parser, OpenCV QR decoder |
| Mobile | Native Android application, Java |
| Detection | Transparent rule-based checks; no machine learning model |

## 🚀 Get started

### 1. Requirements

- Python 3 and `pip`
- MySQL 8 with MySQL Workbench
- Git
- Android Studio and Android SDK, only if running the Android app

### 2. Clone the repository

Open PowerShell in the folder where you want the project, then run:

```powershell
git clone https://github.com/Prathamesh-KP/DB-Bank-Quishing-Incident-Detection.git
cd DB-Bank-Quishing-Incident-Detection
```

This repository folder is the project root. Use your own local clone location; no specific drive or laptop path is required.

### 3. Create the demo database

Start MySQL and connect through MySQL Workbench. On a **fresh demo database**, open and execute these files from the `sql` folder in the order shown:

1. `01_create_database_and_tables.sql`, `02_indexes.sql`, `03_insert_sample_data.sql`
2. `06_views.sql`, `07_functions_and_procedures.sql`, `08_triggers.sql`
3. `09_detection_rules_data.sql`, `10_fraud_detection_procedure.sql`, `11_reporting_views.sql`
4. The numbered migration files `13` through `22`, in numeric order

There is no migration numbered 12 in that sequence. `04_basic_queries.sql` and `05_advanced_queries.sql` contain optional queries. **Do not treat `12_test_scenarios.sql` as a setup migration:** it inserts test transactions and changes demo data. The sample-data script is intended for a fresh database and should not be blindly rerun over existing records. Check Workbench's output for errors before proceeding.

### 4. Configure the application

From the project root:

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Open `.env` in an editor. Set `FINWATCH_DB_USER` and `FINWATCH_DB_PASSWORD` to your MySQL credentials, then paste the generated random value into `SECRET_KEY`. The default database name is `finwatch_db`. Keep `.env` private; it is excluded from Git.

### 5. Install and run

```powershell
python -m pip install -r requirements.txt
python app.py
```

Keep the terminal open and visit:

| Interface | Local address |
|---|---|
| Net banking | [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) |
| Analyst dashboard | [http://127.0.0.1:5000/analyst/login](http://127.0.0.1:5000/analyst/login) |

## 🎬 Demo walkthrough

1. Sign in to the **analyst dashboard** using any analyst username and password, then open **Quishing & incident timelines**.
2. Download the synthetic demonstration email. It contains an example URL and a QR image; neither points to a live phishing site.
3. Select **Rahul Sharma (CUST001)** and upload the `.eml` file. Open the resulting incident to show the extracted links, risk points, and reasons.
4. In a separate browser session, sign in to net banking as `CUST001` using the demo password `Maze@001` and any six-digit OTP. Make a small transfer to a saved beneficiary.
5. Return to the incident and refresh it. Show the matching login, outgoing payment, and payment risk score on the timeline.
6. Record an analyst decision and explain that customer/time correlation is a lead for investigation, not proof of causation.

The timeline looks for events **after incident creation** and within the next 24 hours. A held payment can be approved or rejected separately from the main analyst dashboard.

### Demo customer accounts

These credentials are intentionally public and intended only for the seeded demo database. The website accepts any six-digit demo OTP.

| Customer ID | Demo password | Customer |
|---|---|---|
| CUST001 | Maze@001 | Rahul Sharma |
| CUST002 | Maze@002 | Priya Deshmukh |
| CUST003 | Maze@003 | Amit Patel |
| CUST004 | Maze@004 | Sneha Reddy |
| CUST005 | Maze@005 | Vikram Singh |
| CUST006 | Maze@006 | Ananya Iyer |
| CUST007 | Maze@007 | Rohan Kulkarni |
| CUST008 | Maze@008 | Kavya Nair |
| CUST009 | Maze@009 | Arjun Mehta |
| CUST010 | Maze@010 | Neha Verma |

## 🔎 Risk scoring

The banking engine calculates a **transaction risk score** by adding the points of matching active rules in `detection_rules`. The stored procedure and rule definitions are in `sql/10_fraud_detection_procedure.sql` and `sql/09_detection_rules_data.sql`.

| Banking rule | Points | Banking rule | Points |
|---|---:|---|---:|
| High Amount | 30 | New Device | 20 |
| Night Transaction | 15 | New Beneficiary | 25 |
| Rapid Transactions | 25 | Unusual Amount | 20 |
| Location Change | 15 | Account Drain | 30 |
| Repeated Failures | 20 | | |

The separately calculated **URL risk score** uses structural indicators in `quishing.py`. Neither score is a probability, and the URL rules have not yet been benchmarked against a labelled dataset.

## 📱 Android and remote demos

Open `android_upi` in Android Studio, sync Gradle, and build a debug APK. The mobile app calls Flask's `/api/mobile/*` routes; it does not connect directly to MySQL.

The Android project's `API_BASE_URL` in `android_upi/app/build.gradle` contains a demo-specific ngrok address. For a physical phone on another network, start Flask and a tunnel to port 5000, replace that value with **your own current HTTPS endpoint**, then rebuild and reinstall the APK. The computer running Flask, MySQL, and the tunnel must stay online. Local Android emulators can instead use `http://10.0.2.2:5000`.

> Demo authentication and publicly documented passwords make this application unsuitable for exposure to the public internet. Use synthetic data in a controlled demonstration environment.

## 🧪 Testing

The quishing integration test submits a synthetic email containing a URL and QR attachment, logs in as a demo customer, makes a ₹1 transfer, and records analyst decisions:

```powershell
python -m unittest discover -s tests -p test_quishing_demo.py
```

**Run only against a demo database.** The test creates persistent incidents, login records, decisions, and a ₹1 transfer; it does not automatically remove them.

## 🗂️ Project structure

```text
├── app.py                         Flask portal, API, analyst routes
├── quishing.py                    Offline extraction and URL checks
├── db.py / config.py              MySQL connection and configuration
├── templates/                     Web and analyst pages
├── static/                        Styles and project assets
├── sql/                           Schema, rules, procedures, migrations
├── android_upi/                   Android UPI demonstration app
├── tests/                         Quishing integration test
├── docs/                          Project documentation and test plan
├── requirements.txt               Python dependencies
└── .env.example                   Local configuration template
```

## 🧩 Current scope and next steps

This prototype processes uploaded evidence; it does not continuously ingest a mailbox or SIEM, determine whether a user actually scanned a QR code, expand arbitrary shortened URLs offline, or establish causation. Planned improvements include labelled detection evaluation, richer log ingestion and event provenance, and stronger authentication and deployment controls.

---

<div align="center"><strong>DB Bank</strong> · Built for the Incursion FZ-1 hackathon challenge</div>
