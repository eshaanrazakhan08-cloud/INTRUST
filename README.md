# INTRUST – Your Digital Trust Companion

<p align="center">
  <strong>AI-Assisted Recruitment Scam Detection and Risk Analysis</strong>
</p>

<p align="center">
  An Android application designed to help students, interns and job seekers identify potential warning signs in suspicious recruitment messages, links and documents.
</p>

---

## About the Project

**INTRUST** is a recruitment safety application that helps users examine potentially fraudulent job opportunities before trusting them.

Users can submit suspicious text messages, URLs, PDF documents and images for analysis. The backend processes the submitted information using different intelligence components and returns a risk-oriented assessment.

The goal is to help students and interns make safer decisions, recognise possible recruitment scams and avoid suspicious payment requests or unsafe information-sharing practices.

> INTRUST is a decision-support tool. Its results are not a guarantee that a job offer or employer is genuine or fraudulent. Users should independently verify recruitment opportunities.

## Key Features

- **User Authentication:** Registration and login.
- **Persistent Login:** Secure local session storage.
- **Text Analysis:** Examine suspicious recruitment messages.
- **URL Analysis:** Submit potentially suspicious recruitment links.
- **Document Analysis:** Upload PDF documents and images.
- **Risk Assessment:** Display risk levels, scores and findings returned by the backend.
- **Investigation History:** View previous investigations.
- **User Profile:** View account information and log out.

## Technology Stack

### Android Frontend

| Technology | Purpose |
|---|---|
| Kotlin | Main Android programming language |
| Jetpack Compose | User interface development |
| Retrofit | REST API communication |
| OkHttp | Network communication and file uploads |
| Gson | JSON data conversion |
| AndroidX Security Crypto | Encrypted local session storage |
| Android Studio | Android development environment |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API development |
| Uvicorn | Runs the FastAPI server |
| Supabase | Database services and evidence storage |

### Intelligence Components

The backend includes the following analysis components:

- `text_analysis` – Analyses submitted recruitment text.
- `cybersecurity` – Handles cybersecurity-related checks, particularly suspicious URLs.
- `document_intelligence` – Processes uploaded documents and images.
- `risk_engine` – Combines available findings into a risk assessment.
- `response_adapter` – Formats analysis results for the Android application.

### Development Tools

- Git and GitHub – Source-code version control.
- Android Studio – Android development.
- ChatGPT – Development assistance, code explanations and debugging.

## System Workflow

```text
          USER
           |
           v
     ANDROID APP
           |
           v
   RETROFIT / OKHTTP
           |
           v
      FASTAPI
           |
           v
  INTELLIGENCE MODULES
           |
           v
      RISK ENGINE
           |
           v
    RESPONSE ADAPTER
           |
           v
   ANALYSIS RESULTS
           |
           v
     ANDROID APP
```

The user submits text, a URL or a file through the Android application. The backend processes the request, runs the relevant analysis components and returns a structured risk assessment.

## Project Structure

```text
INTRUST/
│
├── android-app/
│   ├── app/
│   │   └── src/
│   │       └── main/
│   │           ├── java/com/intrust/app/
│   │           │   ├── AuthScreen.kt
│   │           │   ├── MainActivity.kt
│   │           │   ├── HistoryScreen.kt
│   │           │   ├── ProfileScreen.kt
│   │           │   ├── SessionManager.kt
│   │           │   └── data/remote/
│   │           │       ├── ApiClient.kt
│   │           │       ├── ApiModels.kt
│   │           │       └── IntrustApi.kt
│   │           └── res/
│   ├── gradle/
│   ├── build.gradle.kts
│   └── settings.gradle.kts
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   └── requirements.txt
│
├── intelligence/
├── tests/
├── docs/
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

Install the following before starting:

- Python 3.10 or a compatible version supported by the project dependencies.
- Android Studio.
- Android SDK.
- Git.
- A Supabase project with the required configuration.

### 1. Clone the Repository

Clone the development branch:

```bash
git clone --branch feature/backend-api --single-branch https://github.com/eshaanrazakhan08-cloud/INTRUST.git
```

Navigate into the project:

```bash
cd INTRUST
```

### 2. Backend Setup – Windows

Create a Python virtual environment:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure Supabase

The backend uses Supabase for database services and evidence storage.

Each team member must configure their own local environment file:

```text
backend/.env
```

Refer to `backend/app/core/supabase_client.py` for the exact environment variable names required by the current implementation.

Obtain the necessary development credentials through a secure channel.

**Important:** Never commit `.env` files, passwords, private API keys or Supabase service-role keys to GitHub.

### 4. Start the Backend

From the root `INTRUST` directory, with the virtual environment activated, run:

```powershell
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

The local API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

Keep the backend terminal running while testing the Android application.

### 5. Android Application Setup

1. Open Android Studio.
2. Select **Open**.
3. Choose the `INTRUST/android-app` folder.
4. Allow Gradle to sync and download the required dependencies.
5. Connect an Android device or configure an emulator.
6. Run the application.

The Android API base URL is configured in:

```text
app/src/main/java/com/intrust/app/data/remote/ApiClient.kt
```

The current local development configuration uses:

```kotlin
private const val BASE_URL = "http://127.0.0.1:8000/"
```

### 6. Connect a Physical Android Device

For the current local development setup:

1. Enable Developer Options on your Android phone.
2. Enable USB Debugging.
3. Connect the phone to your computer using USB.
4. Verify that ADB detects the phone.
5. Run:

```bash
adb devices
```

Forward port 8000:

```bash
adb reverse tcp:8000 tcp:8000
```

This allows the phone to reach the backend running on the computer.

Keep the USB connection and backend server active while using this development setup.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/register` | User registration |
| POST | `/api/v1/login` | User login |
| POST | `/api/v1/analyze` | Analyse submitted text, URLs or files |
| GET | `/api/v1/investigations` | Retrieve investigation history |

The API uses JSON requests for text-based inputs and multipart requests for file uploads.

For available API documentation, start the backend and visit `/docs`.

## Team – IMPERFECT

**Project Name:** INTRUST

**Institution:** REVA University

**School:** School of CSE (AIML/AIDS)

**Team Members:**

1. Eshaan Raza Khan
2. Surya Narayanan
3. Preksha Suresh
4. A Pragathi
5. Ayesha Mirza

## Current Project Status

**Version:** 1.0.0

Version 1 includes:

- Android application interface.
- User registration and login.
- Persistent login and logout.
- Text, URL and file investigation workflows.
- Backend API integration.
- Risk-oriented analysis results.
- Investigation history.
- User profile.

The application has been built and demonstrated on a physical Android device.

**Current deployment limitation:** The demonstrated backend runs locally on a developer's computer. Public cloud deployment has not yet been completed. The current setup requires a running backend and local device-to-computer connectivity.

## Future Enhancements

- Deploy the backend to a secure cloud hosting platform.
- Enable access without USB or a developer computer.
- Improve investigation result explanations.
- Expand testing with a wider range of recruitment examples.
- Improve evidence presentation and privacy controls.
- Conduct usability testing with students and interns.

## Security Notice

- Never upload `.env` files.
- Never expose API keys, passwords or private credentials.
- Each developer must configure their own local environment.
- Do not commit build folders, virtual environments or other generated files.
- Verify recruitment opportunities independently before making payments or sharing personal information.

## Repository

GitHub: https://github.com/eshaanrazakhan08-cloud/INTRUST

Development Branch: `feature/backend-api`

---

<p align="center">
  <strong>INTRUST – Your Digital Trust Companion</strong><br>
  Developed by Team IMPERFECT<br>
  REVA University | 2026
</p>