
# INTRUST API Contract — v1

**Project:** INTRUST  
**Version:** 1.0  
**Status:** Agreed by both team members

## 1. Purpose

This document defines communication between the INTRUST Android application, FastAPI backend, Supabase database, and intelligence engines.

Both team members must follow this contract to ensure independent development and smooth integration.

## 2. Main Analysis Endpoint

**Endpoint:** `POST /api/v1/analyze`

Supported input types:
- `text`
- `url`
- `image`
- `pdf`

### 2.1 Text and URL Requests

**Content-Type:** `application/json`

Example text request:

```json
{
  "input_type": "text",
  "content": "We are offering a job. Pay a registration fee to secure your position.",
  "source_platform": "WhatsApp"
}
```

Example URL request:

```json
{
  "input_type": "url",
  "content": "https://example.com/job-offer",
  "source_platform": "WhatsApp"
}
```

`source_platform` is optional.

### 2.2 Image and PDF Requests

**Content-Type:** `multipart/form-data`

Required fields:
- `input_type`: `image` or `pdf`
- `file`: Uploaded image or PDF

Optional field:
- `source_platform`: Origin of the content

The backend must validate uploaded files before processing.

## 3. Investigation ID Ownership

The FastAPI backend is responsible for generating a unique `investigation_id`.

Workflow:

1. Receive and validate the request.
2. Generate the investigation ID.
3. Pass the ID and input to the intelligence orchestration layer.
4. Receive the standardized intelligence response.
5. Save the investigation and results in Supabase.
6. Return the final response containing the same investigation ID.

Intelligence modules must not independently generate or replace this ID.

## 4. Risk Scoring Standards

Risk scores range from 0 to 100.

| Score | Risk Level |
|---|---|
| 0–24 | LOW |
| 25–49 | MODERATE |
| 50–74 | HIGH |
| 75–100 | CRITICAL |
| Insufficient evidence | UNKNOWN |

For `UNKNOWN`, `risk_score` must be `null`, not zero.

Insufficient evidence must never automatically be interpreted as proof that an opportunity is safe.

## 5. Standard Analysis Response

All four input types must use the same response structure.

Example:

```json
{
  "investigation_id": "generated-uuid",
  "status": "completed",
  "risk_score": 85,
  "risk_level": "CRITICAL",
  "summary": "The job offer contains multiple suspicious indicators.",
  "explanation": "The analysis identified an upfront payment request.",
  "findings": [],
  "recommendations": [
    "Verify the employer independently before making any payment."
  ],
  "limitations": []
}
```

### Response Fields

| Field | Type | Description |
|---|---|---|
| investigation_id | String | Backend-generated unique ID |
| status | String | Analysis status |
| risk_score | Integer or null | Score from 0–100, or null |
| risk_level | String | Risk classification |
| summary | String | Short analysis summary |
| explanation | String | Explanation of the assessment |
| findings | Array | Identified findings |
| recommendations | Array | Suggested user actions |
| limitations | Array | Missing data or analysis limitations |

## 6. Finding Structure

Every finding must follow this structure:

```json
{
  "finding_id": "finding-001",
  "title": "Upfront payment request",
  "category": "financial",
  "severity": "high",
  "description": "The recruiter requests payment before employment.",
  "confidence": 0.95,
  "evidence": [
    {
      "type": "text",
      "value": "Pay a registration fee to secure your position.",
      "location": "message"
    }
  ],
  "source": {
    "module": "offer_analysis",
    "reference": "finding-reference"
  },
  "score_impact": 25
}
```

### Finding Fields

- `finding_id`: Unique finding identifier.
- `title`: Finding title.
- `category`: Finding category.
- `severity`: Finding severity.
- `description`: Explanation of the finding.
- `confidence`: Confidence value.
- `evidence`: Supporting evidence.
- `source`: Originating intelligence module.
- `score_impact`: Contribution to the risk score.

### Evidence Structure

Each evidence item contains:

- `type`: Evidence type, such as text, URL, image, or document.
- `value`: Actual evidence or extracted content.
- `location`: Where the evidence was found.

### Source Structure

Each source contains:

- `module`: Intelligence module responsible for the finding.
- `reference`: Reference identifying the originating result.

## 7. Analysis Statuses

| Status | Meaning |
|---|---|
| `processing` | Analysis is currently running |
| `completed` | Analysis completed successfully |
| `partial` | Analysis completed with some unavailable components |
| `failed` | Analysis could not be completed |

## 8. Standard Error Codes

Example error response:

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "The supplied input is invalid."
  }
}
```

Supported error codes:

| Error Code | Meaning |
|---|---|
| `INVALID_INPUT` | Invalid request data |
| `UNSUPPORTED_FILE_TYPE` | Unsupported uploaded file |
| `FILE_TOO_LARGE` | Uploaded file exceeds permitted size |
| `EMPTY_CONTENT` | No usable content was supplied |
| `ANALYSIS_FAILED` | Intelligence analysis failed |
| `UNAUTHORIZED` | Authentication is missing or invalid |
| `INTERNAL_SERVER_ERROR` | Unexpected backend error |

## 9. Team Responsibilities

### Member 1 — Android and Backend Integration

- Android application using Kotlin and Jetpack Compose.
- FastAPI backend and API orchestration.
- Investigation ID generation.
- Supabase authentication and persistence.
- Investigation history.
- Upload handling.
- Android-to-backend integration.

### Member 2 — Intelligence Engines

- Job offer analysis.
- URL scanning.
- Image OCR.
- PDF extraction.
- Document analysis.
- Risk aggregation.
- Standardized response adapter.
- Standardized findings and evidence.

Both members must follow this shared API contract.

## 10. Security and Privacy

- Authentication must be enforced for investigation records.
- Users must only access their own investigation history and evidence.
- Supabase service-role credentials must remain on the backend.
- Uploaded evidence must be stored in private storage.
- File types and sizes must be validated.
- URL scanning must include SSRF protections.
- Sensitive credentials must never be committed to GitHub.

## 11. Details to Finalize Before Implementation

The following details remain open:

1. Maximum permitted upload size.
2. Exact allowed image and PDF formats.
3. Complete finding category and severity values.
4. Whether analysis is synchronous or asynchronous.
5. Whether a separate endpoint is needed to retrieve an investigation by ID.

---

**Document:** `docs/api-contract.md`  
**Project:** INTRUST  
**Contract Version:** 1.0
