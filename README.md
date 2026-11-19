# Hospital Readmission Analysis

**Status: Work in Progress | November 2026–Present**

## Project Overview

This project explores 30-day hospital readmissions using synthetic patient data generated with Synthea and formatted using the HL7 FHIR R4 standard.

The goal is to build an end-to-end healthcare analytics pipeline that transforms raw FHIR JSON data into structured datasets for statistical analysis and interactive reporting.

The project combines healthcare data engineering, SQL, Python, Microsoft Fabric, and Power BI to investigate patient and hospitalization characteristics associated with readmissions.

Because the data is synthetic, findings will be interpreted as demonstrations of analytical methods rather than evidence of real-world clinical relationships.

## Research Questions

**Primary question:**

Which patient and hospitalization characteristics are associated with 30-day inpatient readmissions?

**Supporting questions:**

1. How is chronic disease burden associated with 30-day readmission?
2. Is prior hospitalization history associated with readmission?
3. How does hospital length of stay relate to readmission?
4. Do readmission rates differ by age and sex, and do these differences persist after adjusting for other characteristics?

## Data Source

**Synthea — Synthetic Patient Generator**

Synthea generates synthetic electronic health records that simulate patient histories, encounters, diagnoses, procedures, medications, and other healthcare events.

The dataset is exported as HL7 FHIR R4 JSON Bundles.

## Understanding HL7 FHIR and Synthea Data

HL7 FHIR (Fast Healthcare Interoperability Resources) is a healthcare data exchange standard developed by HL7 International. It organizes healthcare information into standardized resources such as Patient, Encounter, Condition, and Observation.

Synthea generates synthetic electronic health records and can export them directly in HL7 FHIR R4 format.

This means the project's synthetic data uses the same FHIR resource structure as data exchanged by healthcare systems that implement FHIR R4, although the patient information is simulated.

### Example 1 — HL7 FHIR R4 Encounter Structure

The following is a simplified example of a FHIR Encounter resource:

```json
{
  "resourceType": "Encounter",
  "id": "encounter-001",
  "status": "finished",
  "class": {
    "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
    "code": "AMB"
  },
  "subject": {
    "reference": "Patient/patient-001"
  },
  "period": {
    "start": "2025-03-10T08:00:00Z",
    "end": "2025-03-10T09:00:00Z"
  }
}
```

### Example 2 — Actual Synthea-Generated Encounter

The following resource was extracted from the project's synthetic FHIR dataset:

```json
{
  "resourceType": "Encounter",
  "id": "974db4ea-7d38-9a4f-e0fb-82a0483bb763",
  "status": "finished",
  "class": {
    "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
    "code": "AMB"
  },
  "subject": {
    "reference": "urn:uuid:974db4ea-7d38-9a4f-53ad-38f1742521da"
  },
  "period": {
    "start": "2015-12-18T17:28:55-06:00",
    "end": "2015-12-18T17:43:55-06:00"
  }
}
```

*The Synthea example contains selected fields from an actual generated resource; additional fields have been omitted for readability.*

### Comparing the Structures

| FHIR field | Standard FHIR example | Synthea output |
|---|---|---|
| `resourceType` | Encounter | Encounter |
| `id` | Encounter identifier | Generated encounter identifier |
| `status` | finished | finished |
| `class.code` | AMB | AMB |
| `subject.reference` | Patient reference | Patient reference using a UUID |
| `period.start` | ISO 8601 timestamp | ISO 8601 timestamp |
| `period.end` | ISO 8601 timestamp | ISO 8601 timestamp |

Both examples use the same FHIR R4 resource structure.

Differences in identifier values, reference formats, and timestamps do not mean they use different data standards.

### How Synthea Organizes the Data

Synthea exports the project's patient records as FHIR Bundles. Each patient-level Bundle contains multiple healthcare resources.

A simplified Bundle structure looks like this:

```json
{
  "resourceType": "Bundle",
  "type": "transaction",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient"
      }
    },
    {
      "resource": {
        "resourceType": "Encounter"
      }
    },
    {
      "resource": {
        "resourceType": "Condition"
      }
    }
  ]
}
```

This structure allows patient demographics, healthcare encounters, diagnoses, and other information to be represented within a single FHIR Bundle.

For the readmission analysis, the pipeline will extract these resources into structured tables and establish relationships between patients, hospitalizations, and clinical conditions.

**Key distinction:** Synthea generates synthetic healthcare information, but the exported JSON uses the HL7 FHIR R4 standard rather than a proprietary Synthea data format.

### Initial Data Exploration

A pilot dataset was generated using Synthea and validated with Python.

| Metric | Result |
|---|---:|
| Valid FHIR JSON files | 1,111 |
| Invalid JSON files | 0 |
| Total FHIR resources | 1,397,163 |
| Raw dataset size | 4.15 GB |
| Transaction Bundles | 1,109 |
| Batch Bundles | 2 |

An initial generation attempt produced incomplete JSON files following a local storage issue. The dataset was regenerated and successfully validated.

The pilot is being used to examine FHIR resource structures, assess inpatient encounter availability, and determine whether additional synthetic data is needed.

## Study Design

The planned analysis will focus on adult patients aged 18 or older.

A 30-day readmission will be defined as a subsequent qualifying inpatient hospitalization occurring within 30 days after discharge from an eligible index hospitalization.

The study will use a 12-month index admission period with sufficient follow-up to evaluate readmissions.

Planned exclusions include outpatient and emergency-department-only visits, invalid encounters, deaths at discharge, and hospitalizations without sufficient follow-up.

Transfers and overlapping encounters will be evaluated to avoid incorrectly identifying separate hospitalizations.

## Technology Stack

| Technology / Framework | Purpose |
|---|---|
| Python | FHIR data parsing, validation, transformation, and statistical analysis |
| SQL | Data transformation, feature engineering, and readmission identification |
| Synthea | Synthetic electronic health record generation |
| HL7 FHIR R4 | Standardized healthcare data structure and interoperability |
| Microsoft Fabric | Lakehouse environment, data ingestion, and ELT orchestration |
| Medallion Architecture | Bronze, Silver, and Gold data layers for progressively transforming raw healthcare data into analytics-ready datasets |
| Delta Lake | Structured data storage and table management |
| Power BI | Interactive dashboards and reporting |
| Git/GitHub | Version control, documentation, and reproducibility |

## Planned Data Architecture

**Synthea FHIR JSON → Microsoft Fabric Lakehouse → Statistical Analysis → Power BI**

### Bronze Layer — Raw Data

Preserve the original FHIR JSON data and capture ingestion metadata for traceability and reproducibility.

### Silver Layer — Cleaned and Structured Data

Parse FHIR Bundles into structured healthcare tables, including:

- Patients
- Encounters
- Conditions and diagnoses
- Additional relevant clinical resources

Apply data-quality checks, standardize timestamps, validate identifiers, and establish relationships between resources.

### Gold Layer — Analytics-Ready Data

Create hospitalization-level datasets containing:

- Patient demographics
- Index admission and discharge dates
- Hospital length of stay
- Chronic condition indicators and comorbidity burden
- Prior hospitalization history
- 30-day readmission outcomes

The pipeline will also demonstrate incremental ingestion and repeatable transformations.

## Planned Statistical Analysis

The analysis will use descriptive statistics and statistical inference to investigate factors associated with readmission.

Planned methods include:

- Readmission rates and descriptive comparisons
- Confidence intervals
- Hypothesis testing
- Logistic regression
- Adjusted odds ratios and model diagnostics

Statistical methods will be selected based on the available data, number of readmission events, and suitability of the synthetic dataset.

## Planned Power BI Dashboard

The dashboard will provide interactive views of:

- Total eligible hospitalizations
- Overall 30-day readmission rate
- Readmission rates by age and sex
- Chronic conditions and comorbidity burden
- Length-of-stay patterns
- Prior hospitalization history

## Project Progress

### Completed

- [x] Established the local project environment
- [x] Generated an initial synthetic patient dataset using Synthea
- [x] Validated regenerated FHIR JSON files
- [x] Identified FHIR Bundle types and resource counts
- [x] Examined the structure of Patient and Encounter resources
- [x] Documented initial data-quality findings

### In Progress / Next Steps

- [ ] Analyze encounter classifications and inpatient hospitalization counts
- [ ] Evaluate the availability of 30-day readmission events
- [ ] Build the Microsoft Fabric Bronze, Silver, and Gold pipeline
- [ ] Implement incremental ingestion and data-quality validation
- [ ] Develop SQL logic for identifying 30-day readmissions
- [ ] Engineer patient and hospitalization features
- [ ] Perform statistical analysis
- [ ] Build and publish the Power BI dashboard
- [ ] Document findings, limitations, and reproducibility instructions

## Data Availability and Reproducibility

The complete synthetic FHIR dataset is not included in this repository because of its size.

The repository is intended to contain the code, notebooks, configuration details, and documentation needed to reproduce the workflow.

No real patient records are used in this project.

## Limitations

Synthea produces simulated healthcare data, and its encounter patterns may not reflect real-world hospitalization and readmission rates.

The availability of readmission events and clinical variation will be evaluated before finalizing the statistical analysis.

Results should not be interpreted as clinical evidence or used to guide patient care.

## Project Status

**Work in Progress**

The current focus is FHIR data exploration and validation. Data engineering, statistical analysis, and dashboard development are planned for subsequent stages.