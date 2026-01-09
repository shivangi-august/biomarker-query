query_definitions = {
    "hematocrit": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'hematocrit'
  AND match(name, '(?i)p.?c.?v|ha?emato|h.?c.?t|pack|cell vol')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 100.0""",
        "bmid": "hematocrit",
        "created_at": "2026-01-09T12:10:21.226944",
        "updated_at": "2026-01-09T14:18:25.046941"
    },
    "wbc": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'wbc'
  AND match(name, '(?i)w.?\s?b.?\s?c|leuco|leuko|t.?l.?c|white')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "wbc",
        "created_at": "2026-01-09T14:27:15.194289",
        "updated_at": "2026-01-09T14:30:17.779927"
    },
    "platelets": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'platelets'
  AND match(name, '(?i)plat|plt')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "platelets",
        "created_at": "2026-01-09T14:33:26.500061",
        "updated_at": "2026-01-09T14:33:26.500084"
    },
    "rbc-blood": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'rbc-blood'
  AND match(name, '(?i)r\s?.?\s?b.?\s?c|red blood|eryth')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "rbc-blood",
        "created_at": "2026-01-09T14:39:04.457808",
        "updated_at": "2026-01-09T14:39:04.457832"
    },
    "rdw-cv": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'rdw-cv'
  AND match(name, '(?i)rd\s?w\s?-?\s?\(?\_?[cv]?|red cell|width')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "rdw-cv",
        "created_at": "2026-01-09T14:42:29.264008",
        "updated_at": "2026-01-09T14:42:29.264031"
    },
    "esr": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'esr'
  AND match(name, '(?i)e.?s.?r|sedim')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "esr",
        "created_at": "2026-01-09T14:43:27.815563",
        "updated_at": "2026-01-09T14:43:27.815585"
    },
    "bilirubin-total": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'bilirubin-total'
  AND match(name, '(?i)bil[irubin,ut]')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "bilirubin-total",
        "created_at": "2026-01-09T14:47:39.950304",
        "updated_at": "2026-01-09T14:48:51.004322"
    },
    "albumin": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'albumin'
  AND match(name, '(?i)albumin')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "albumin",
        "created_at": "2026-01-09T16:03:55.036288",
        "updated_at": "2026-01-09T16:03:55.036320"
    },
    "alp": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'alp'
  AND match(name, '(?i)alp|alk')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "alp",
        "created_at": "2026-01-09T16:07:01.730570",
        "updated_at": "2026-01-09T16:07:01.730596"
    },
    "globulin-total": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'globulin-total'
  AND match(name, '(?i)globulin')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "globulin-total",
        "created_at": "2026-01-09T16:08:17.618046",
        "updated_at": "2026-01-09T16:08:17.618077"
    },
    "albumin-globulin": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'albumin-globulin'
  AND match(name, '(?i)a/g|ratio|albumin\s?[/:\s]\s?globulin|alb/gl')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "albumin-globulin",
        "created_at": "2026-01-09T16:10:14.558650",
        "updated_at": "2026-01-09T16:10:14.558676"
    },
    "ldl-cholesterol": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'ldl-cholesterol'
  AND match(name, '(?i)l.?\s?d.?\s?l|low den')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "ldl-cholesterol",
        "created_at": "2026-01-09T16:12:10.350826",
        "updated_at": "2026-01-09T16:12:10.350854"
    },
    "hdl-cholesterol": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'hdl-cholesterol'
  AND match(name, '(?i)h.?\s?d.?\s?l|high[-\s]den')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "hdl-cholesterol",
        "created_at": "2026-01-09T16:15:28.462161",
        "updated_at": "2026-01-09T16:15:59.082641"
    },
    "vldl-cholesterol": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'vldl-cholesterol'
  AND match(name, '(?i)v.?\s?l.?\s?d.?\s?l|VERY LOW')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "vldl-cholesterol",
        "created_at": "2026-01-09T16:20:02.997876",
        "updated_at": "2026-01-09T16:20:02.997900"
    },
    "triglycerides": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'triglycerides'
  AND match(name, '(?i)trig')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "triglycerides",
        "created_at": "2026-01-09T17:14:13.925412",
        "updated_at": "2026-01-09T18:16:25.544865"
    },
    "glucose-fasting": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'glucose-fasting'
  AND match(name, '(?i)fasting')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "glucose-fasting",
        "created_at": "2026-01-09T17:25:00.801974",
        "updated_at": "2026-01-09T17:25:00.802006"
    },
    "hemoglobin": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'hemoglobin'
  AND unit IN ('g/dL','g/dl','gm/dl','gm/dL','gms/dl','Gm/dl','gms%','gms %','gm%','gm %','gms','Gms%','Gms %','Gm%','gms/dL','gm','g%','mg/dl','G%','GM%','Grams%','Gms/dl','G/dl','grams','grams%','GM/DL','g/d','grams/dL','gr/dl','gm/d','%','Gms/dL','grams/dl','g / dl','gm / dl','qm%')
  AND match(name, '(?i)h.*b')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 50""",
        "bmid": "hemoglobin",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "mchc": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'mchc'
  AND match(name, '(?i)mchc|m\s?.?\s?c\s?.?\s?h\s?.?\s?c|conc|mean\s+co?e?')
  AND match(unit, '(?i)gm?s?\s*[/.%]\s*(dl|%)?|%')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 50""",
        "bmid": "mchc",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "creatinine": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'creatinine'
  AND (match(name, '(?i)creatinin') OR match(name, '(?i)serum.*creat'))
  AND match(unit, '(?i)mgs?.?\s*/*\s*dl[.]*|mgs?\s?%')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 25""",
        "bmid": "creatinine",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "mch": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'mch'
  AND match(name, '(?i)m.?\s?c.?\s?h.?\s*|mean co?e?')
  AND NOT match(name, '(?i)mchc|M\s?.?C\s?.?H\s?.?C|conc')
  AND match(unit, '(?i)pg|pq|pico|pr|p9|pc|pb|pa')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 50""",
        "bmid": "mch",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "hba1c": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'hba1c'
  AND match(name, '(?i)hba1c|Hemoglobin|Glycated|glycosylated')
  AND match(unit, '(?i)%')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 15""",
        "bmid": "hba1c",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "mcv": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'mcv'
  AND match(unit, '(?i)fl|il|f1|fi|femto')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "mcv",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "alt": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'alt'
  AND match(name, '(?i)alanine|alt|s.?\s?g.?\s?p.?\s?t')
  AND match(unit, '(?i)u/?\s?l|u/i|units/l')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 200""",
        "bmid": "alt",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "ast": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'ast'
  AND match(name, '(?i)aspar|ast|s.?\s?g.?\s?o.?\s?t')
  AND match(unit, '(?i)u/?\s?l|u/i|units/l')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL""",
        "bmid": "ast",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "gfr": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'gfr'
  AND match(name, '(?i)gfr|glomerular')
  AND match(unit, '(?i)mL/min[/1.73\s?m]?')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 200""",
        "bmid": "gfr",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "cea": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'cea'
  AND match(name, '(?i)cea|carcino')
  AND match(unit, '(?i)ng/ml|ug/l')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.01 AND 100""",
        "bmid": "cea",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "ca-125": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'ca-125'
  AND match(name, '(?i)ca.*125')
  AND match(unit, '(?i)u/ml')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0 AND 200000""",
        "bmid": "ca-125",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "eag": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'eag'
  AND match(name, '(?i)glucose|eag')
  AND match(unit, '(?i)mgs?\s?/\s?dl?')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.1 AND 600""",
        "bmid": "eag",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:00:00.000000"
    },
    "ggt": {
        "query": """SELECT *
FROM extracted_biomarkers AS eb
WHERE
bmid = 'ggt'
  AND match(name, '(?i)ggt|gamma')
  AND match(unit, '(?i)i?u/?i?l?')
  AND eb.value REGEXP '^[0-9]+\.?[0-9]*$'
  AND eb.value <> ''
  AND eb.value IS NOT NULL
  AND CAST(eb.value AS FLOAT) BETWEEN 0.01 AND 200""",
        "bmid": "ggt",
        "created_at": "2026-01-09T18:00:00.000000",
        "updated_at": "2026-01-09T18:11:44.584111"
    },
}
