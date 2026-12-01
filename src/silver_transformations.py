"""Shared SQL transformations for the Silver layer."""

patient_transformation_sql = """
WITH patient_base AS (
    SELECT
        resource_id AS patient_id,
        json_extract_string(resource_json, '$.gender') AS gender,
        TRY_CAST(
            json_extract_string(resource_json, '$.birthDate')
            AS DATE
        ) AS birth_date,
        TRY_CAST(
            json_extract_string(resource_json, '$.deceasedDateTime')
            AS TIMESTAMPTZ
        ) AS deceased_datetime,
        json_extract_string(
            resource_json, '$.maritalStatus.coding[0].code'
        ) AS marital_status_code,
        json_extract_string(
            resource_json, '$.maritalStatus.coding[0].display'
        ) AS marital_status_description,
        resource_json
    FROM bronze.main.bronze_fhir_resources
    WHERE resource_type = 'Patient'
),

birth_sex AS (
    SELECT
        p.patient_id,
        json_extract_string(e.value, '$.valueCode') AS birth_sex
    FROM patient_base p
    CROSS JOIN LATERAL
        json_each(p.resource_json, '$.extension') e
    WHERE json_extract_string(e.value, '$.url') =
        'http://hl7.org/fhir/us/core/StructureDefinition/us-core-birthsex'
),

race AS (
    SELECT
        p.patient_id,
        json_extract_string(
            r.value, '$.valueCoding.code'
        ) AS race_code,
        json_extract_string(
            r.value, '$.valueCoding.display'
        ) AS race_description
    FROM patient_base p
    CROSS JOIN LATERAL
        json_each(p.resource_json, '$.extension') e
    CROSS JOIN LATERAL
        json_each(e.value, '$.extension') r
    WHERE json_extract_string(e.value, '$.url') =
        'http://hl7.org/fhir/us/core/StructureDefinition/us-core-race'
    AND json_extract_string(r.value, '$.url') = 'ombCategory'
),

ethnicity AS (
    SELECT
        p.patient_id,
        json_extract_string(
            eth.value, '$.valueCoding.code'
        ) AS ethnicity_code,
        json_extract_string(
            eth.value, '$.valueCoding.display'
        ) AS ethnicity_description
    FROM patient_base p
    CROSS JOIN LATERAL
        json_each(p.resource_json, '$.extension') e
    CROSS JOIN LATERAL
        json_each(e.value, '$.extension') eth
    WHERE json_extract_string(e.value, '$.url') =
        'http://hl7.org/fhir/us/core/StructureDefinition/us-core-ethnicity'
    AND json_extract_string(eth.value, '$.url') = 'ombCategory'
)

SELECT
    p.* EXCLUDE (resource_json),
    b.birth_sex,
    r.race_code,
    r.race_description,
    eth.ethnicity_code,
    eth.ethnicity_description
FROM patient_base p
LEFT JOIN birth_sex b ON p.patient_id = b.patient_id
LEFT JOIN race r ON p.patient_id = r.patient_id
LEFT JOIN ethnicity eth ON p.patient_id = eth.patient_id
"""

encounter_transformation_sql = """
SELECT
        resource_id AS encounter_id,

        regexp_replace(
            json_extract_string(resource_json, '$.subject.reference'),
            '^urn:uuid:',
            ''
        ) AS patient_id,

        json_extract_string(
            resource_json, '$.status'
        ) AS encounter_status,

        json_extract_string(
            resource_json, '$.class.code'
        ) AS encounter_class,

        json_extract_string(
            resource_json, '$.type[0].coding[0].code'
        ) AS encounter_type_code,

        json_extract_string(
            resource_json, '$.type[0].coding[0].display'
        ) AS encounter_type_description,

        json_extract_string(
            resource_json, '$.type[0].coding[0].system'
        ) AS encounter_type_system,

        TRY_CAST(
            json_extract_string(resource_json, '$.period.start')
            AS TIMESTAMPTZ
        ) AS encounter_start,

        TRY_CAST(
            json_extract_string(resource_json, '$.period.end')
            AS TIMESTAMPTZ
        ) AS encounter_end,

        json_extract_string(
            resource_json, '$.reasonCode[*].coding[*].code'
        ) AS reason_codes,

        json_extract_string(
            resource_json, '$.reasonCode[*].coding[*].display'
        ) AS reason_descriptions,

        json_extract_string(
            resource_json, '$.reasonCode[*].coding[*].system'
        ) AS reason_systems,

        json_extract_string(
            resource_json, '$.location[*].location.reference'
        ) AS location_references,

        json_extract_string(
            resource_json, '$.serviceProvider.reference'
        ) AS service_provider_reference,

        json_extract_string(
            resource_json,
            '$.hospitalization.dischargeDisposition.coding[0].code'
        ) AS discharge_disposition_code,

        json_extract_string(
            resource_json,
            '$.hospitalization.dischargeDisposition.coding[0].display'
        ) AS discharge_disposition_description,

        json_extract_string(
            resource_json,
            '$.hospitalization.dischargeDisposition.coding[0].system'
        ) AS discharge_disposition_system

    FROM bronze.main.bronze_fhir_resources
    WHERE resource_type = 'Encounter'
"""

condition_transformation_sql = """
SELECT
        resource_id AS condition_id,

        regexp_replace(
            json_extract_string(resource_json, '$.subject.reference'),
            '^urn:uuid:', ''
        ) AS patient_id,

        regexp_replace(
            json_extract_string(resource_json, '$.encounter.reference'),
            '^urn:uuid:', ''
        ) AS encounter_id,

        json_extract_string(resource_json, '$.clinicalStatus.coding[0].code')
            AS clinical_status,

        json_extract_string(resource_json, '$.verificationStatus.coding[0].code')
            AS verification_status,

        json_extract_string(resource_json, '$.category[*].coding[*].code')
            AS category_codes,

        json_extract_string(resource_json, '$.code.coding[0].code')
            AS condition_code,

        json_extract_string(resource_json, '$.code.coding[0].display')
            AS condition_description,

        json_extract_string(resource_json, '$.code.coding[0].system')
            AS condition_code_system,

        TRY_CAST(
            json_extract_string(resource_json, '$.onsetDateTime')
            AS TIMESTAMPTZ
        ) AS onset_datetime,

        TRY_CAST(
            json_extract_string(resource_json, '$.recordedDate')
            AS TIMESTAMPTZ
        ) AS recorded_datetime,

        TRY_CAST(
            json_extract_string(resource_json, '$.abatementDateTime')
            AS TIMESTAMPTZ
        ) AS abatement_datetime

    FROM bronze.main.bronze_fhir_resources
    WHERE resource_type = 'Condition'
"""

observation_transformation_sql = """
SELECT
        resource_id AS observation_id,

        regexp_replace(
            json_extract_string(resource_json, '$.subject.reference'),
            '^urn:uuid:', ''
        ) AS patient_id,

        regexp_replace(
            json_extract_string(resource_json, '$.encounter.reference'),
            '^urn:uuid:', ''
        ) AS encounter_id,

        json_extract_string(resource_json, '$.status')
            AS observation_status,

        json_extract_string(resource_json, '$.category[*].coding[*].code')
            AS category_codes,

        json_extract_string(resource_json, '$.code.coding[0].code')
            AS observation_code,

        json_extract_string(resource_json, '$.code.coding[0].display')
            AS observation_description,

        json_extract_string(resource_json, '$.code.coding[0].system')
            AS observation_code_system,

        json_extract_string(resource_json, '$.code.coding[*].code')
            AS observation_codes,

        json_extract_string(resource_json, '$.code.coding[*].display')
            AS observation_descriptions,

        json_extract_string(resource_json, '$.code.coding[*].system')
            AS observation_code_systems,

        TRY_CAST(
            json_extract_string(resource_json, '$.effectiveDateTime')
            AS TIMESTAMPTZ
        ) AS effective_datetime,

        TRY_CAST(
            json_extract_string(resource_json, '$.issued')
            AS TIMESTAMPTZ
        ) AS issued_datetime,

        TRY_CAST(
            json_extract_string(resource_json, '$.valueQuantity.value')
            AS DOUBLE
        ) AS value_numeric,

        json_extract_string(resource_json, '$.valueQuantity.unit')
            AS value_unit,

        json_extract_string(resource_json, '$.valueQuantity.code')
            AS value_unit_code,

        json_extract_string(resource_json, '$.valueQuantity.system')
            AS value_unit_system,

        json_extract_string(
            resource_json, '$.valueCodeableConcept.coding[0].code'
        ) AS value_code,

        json_extract_string(
            resource_json, '$.valueCodeableConcept.coding[0].display'
        ) AS value_description,

        json_extract_string(
            resource_json, '$.valueCodeableConcept.coding[0].system'
        ) AS value_code_system,

        json_extract_string(resource_json, '$.valueString')
            AS value_text

    FROM bronze.main.bronze_fhir_resources
    WHERE resource_type = 'Observation'
"""

component_transformation_sql = """
SELECT
        o.resource_id AS observation_id,
        CAST(c.key AS INTEGER) AS component_index,

        json_extract_string(c.value, '$.code.coding[0].code')
            AS component_code,

        json_extract_string(c.value, '$.code.coding[0].display')
            AS component_description,

        json_extract_string(c.value, '$.code.coding[0].system')
            AS component_code_system,

        TRY_CAST(
            json_extract_string(c.value, '$.valueQuantity.value')
            AS DOUBLE
        ) AS value_numeric,

        json_extract_string(c.value, '$.valueQuantity.unit')
            AS value_unit,

        json_extract_string(c.value, '$.valueQuantity.code')
            AS value_unit_code,

        json_extract_string(c.value, '$.valueQuantity.system')
            AS value_unit_system,

        json_extract_string(c.value, '$.valueCodeableConcept.coding[0].code')
            AS value_code,

        json_extract_string(c.value, '$.valueCodeableConcept.coding[0].display')
            AS value_description,

        json_extract_string(c.value, '$.valueCodeableConcept.coding[0].system')
            AS value_code_system,

        json_extract_string(c.value, '$.valueString')
            AS value_text

    FROM bronze.main.bronze_fhir_resources o

    CROSS JOIN LATERAL
        json_each(o.resource_json, '$.component') c

    WHERE o.resource_type = 'Observation'
"""

medication_request_transformation_sql = """
WITH medication_lookup AS (
        SELECT
            resource_id AS medication_id,

            json_extract_string(resource_json, '$.code.coding[0].code')
                AS medication_code,

            json_extract_string(resource_json, '$.code.coding[0].display')
                AS medication_description,

            json_extract_string(resource_json, '$.code.coding[0].system')
                AS medication_code_system

        FROM bronze.main.bronze_fhir_resources
        WHERE resource_type = 'Medication'
    )

    SELECT
        r.resource_id AS medication_request_id,

        regexp_replace(
            json_extract_string(r.resource_json, '$.subject.reference'),
            '^urn:uuid:', ''
        ) AS patient_id,

        regexp_replace(
            json_extract_string(r.resource_json, '$.encounter.reference'),
            '^urn:uuid:', ''
        ) AS encounter_id,

        json_extract_string(r.resource_json, '$.status')
            AS medication_request_status,

        json_extract_string(r.resource_json, '$.intent')
            AS medication_request_intent,

        json_extract_string(r.resource_json, '$.category[*].coding[*].code')
            AS medication_request_category_codes,

        TRY_CAST(
            json_extract_string(r.resource_json, '$.authoredOn')
            AS TIMESTAMPTZ
        ) AS authored_datetime,

        json_extract_string(r.resource_json, '$.medicationReference.reference')
            AS medication_reference,

        COALESCE(
            json_extract_string(
                r.resource_json, '$.medicationCodeableConcept.coding[0].code'
            ),
            m.medication_code
        ) AS medication_code,

        COALESCE(
            json_extract_string(
                r.resource_json, '$.medicationCodeableConcept.coding[0].display'
            ),
            m.medication_description
        ) AS medication_description,

        COALESCE(
            json_extract_string(
                r.resource_json, '$.medicationCodeableConcept.coding[0].system'
            ),
            m.medication_code_system
        ) AS medication_code_system,

        json_extract_string(r.resource_json, '$.reasonReference[*].reference')
            AS reason_references,

        json_extract_string(r.resource_json, '$.reasonCode[*].coding[*].code')
            AS reason_codes,

        json_extract_string(r.resource_json, '$.reasonCode[*].coding[*].display')
            AS reason_descriptions,

        json_extract_string(r.resource_json, '$.dosageInstruction[*].text')
            AS dosage_instructions

    FROM bronze.main.bronze_fhir_resources r

    LEFT JOIN medication_lookup m
        ON regexp_replace(
            json_extract_string(
                r.resource_json, '$.medicationReference.reference'
            ),
            '^urn:uuid:', ''
        ) = m.medication_id

    WHERE r.resource_type = 'MedicationRequest'
"""

procedure_transformation_sql = """
SELECT
        resource_id AS procedure_id,

        regexp_replace(
            json_extract_string(resource_json, '$.subject.reference'),
            '^urn:uuid:', ''
        ) AS patient_id,

        regexp_replace(
            json_extract_string(resource_json, '$.encounter.reference'),
            '^urn:uuid:', ''
        ) AS encounter_id,

        json_extract_string(resource_json, '$.status')
            AS procedure_status,

        json_extract_string(resource_json, '$.code.coding[0].code')
            AS procedure_code,

        json_extract_string(resource_json, '$.code.coding[0].display')
            AS procedure_description,

        json_extract_string(resource_json, '$.code.coding[0].system')
            AS procedure_code_system,

        TRY_CAST(
            json_extract_string(resource_json, '$.performedPeriod.start')
            AS TIMESTAMPTZ
        ) AS performed_start,

        TRY_CAST(
            json_extract_string(resource_json, '$.performedPeriod.end')
            AS TIMESTAMPTZ
        ) AS performed_end,

        json_extract_string(resource_json, '$.location.reference')
            AS location_reference,

        json_extract_string(resource_json, '$.location.display')
            AS location_description,

        json_extract_string(resource_json, '$.reasonReference[*].reference')
            AS reason_references,

        json_extract_string(resource_json, '$.reasonCode[*].coding[*].code')
            AS reason_codes,

        json_extract_string(resource_json, '$.reasonCode[*].coding[*].display')
            AS reason_descriptions

    FROM bronze.main.bronze_fhir_resources
    WHERE resource_type = 'Procedure'
"""
