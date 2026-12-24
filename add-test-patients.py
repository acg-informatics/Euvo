"""Stores ten made-up heart failure patients in the public SMART Health IT R4 sandbox.

Run it with: python3 add-test-patients.py
Every record has a fixed ID, so a second run updates the same ten patients and moves their dates
to today. Each record carries the FHIR label for test data (HTEST). Never put real information here.
"""
import datetime
import json
import subprocess
import sys

SERVER = sys.argv[1] if len(sys.argv) > 1 else "https://r4.smarthealthit.org"
LOINC, SNOMED, TERMS = "http://loinc.org", "http://snomed.info/sct", "http://terminology.hl7.org/CodeSystem/"
TODAY = datetime.date.today()

# LOINC code, name and unit of each lab. MCV, MCH, MCHC and total cholesterol are worked out below.
LABS = [
    ("2951-2", "Sodium", "mmol/L"), ("2823-3", "Potassium", "mmol/L"), ("2075-0", "Chloride", "mmol/L"), ("2028-9", "Carbon dioxide", "mmol/L"),
    ("3094-0", "Urea nitrogen", "mg/dL"), ("2160-0", "Creatinine", "mg/dL"), ("2345-7", "Glucose", "mg/dL"), ("17861-6", "Calcium", "mg/dL"),
    ("6690-2", "White blood cells", "10*3/uL"), ("789-8", "Red blood cells", "10*6/uL"), ("718-7", "Hemoglobin", "g/dL"), ("4544-3", "Hematocrit", "%"),
    ("788-0", "RDW", "%"), ("777-3", "Platelets", "10*3/uL"),
    ("13457-7", "LDL cholesterol", "mg/dL"), ("2085-9", "HDL cholesterol", "mg/dL"), ("2571-8", "Triglycerides", "mg/dL"), ("4548-4", "Hemoglobin A1c", "%"),
    ("98979-8", "eGFR", "mL/min/1.73 m2"), ("33762-6", "NT-proBNP", "pg/mL"), ("19123-9", "Magnesium", "mg/dL")]

# Shared by all ten patients.
CLINIC = "Test Heart Clinic"
HOSPITAL = "Test Hospital"
DOCTORS = {"ellwick": ("Nora", "Ellwick", "555-0142"), "renner": ("Paul", "Renner", "555-0155"),
           "tarsley": ("Owen", "Tarsley", "555-0167"), "marsh": ("Lena", "Marsh", "555-0178")}
ONCE, TWICE = "One tablet, once a day", "One tablet, twice a day"

# "days" always means days before today. Readings go from the first to the last of 13 weeks.
PATIENTS = [
    {
        "name": ("Mr.", "Walter"), "sex": "male", "born": "1956-04-12", "height": 178, "doctors": ("ellwick", "tarsley"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 705), ("53741008", "Coronary artery disease", 2900), ("38341003", "Hypertension", 5100),
                      ("44054006", "Type 2 diabetes mellitus", 3300), ("55822004", "Hyperlipidemia", 4300)],
        "echo": [(700, 28, "LVEF 28%, severely reduced. LV dilated with inferior and septal hypokinesis. Moderate mitral regurgitation. No LV thrombus seen."),
                 (470, 35, "LVEF 35%, improved from 28%. LV mildly dilated. Mild to moderate mitral regurgitation."),
                 (120, 40, "LVEF 40%, improved from 35%. Mild inferior hypokinesis. Mild mitral regurgitation. Normal RV size and function.")],
        "stay": (131, 4, "Acute on chronic heart failure"),
        "ecg": "Sinus rhythm, 88 beats/min. Old inferior Q waves. No acute ST-segment changes.",
        "xray": "Pulmonary vascular congestion. Small bilateral pleural effusions. Enlarged cardiac silhouette.",
        "weight": [85.5, 84.9, 84.4, 83.9, 83.2, 82.8, 82.4], "pressure": ((128, 80), (116, 72)), "heart": (80, 64), "breaths": (19, 16), "oxygen": (94, 97),
        "labs": [138, 4.6, 102, 26, 22, 1.12, 128, 9.3, 6.8, 4.72, 14.1, 42.4, 13.4, 224, 72, 42, 138, 6.9, 71, 640, 2.0],
        "medicines": [("Sacubitril 49 MG / Valsartan 51 MG Oral Tablet", TWICE), ("Carvedilol 12.5 MG Oral Tablet", TWICE), ("Spironolactone 25 MG Oral Tablet", ONCE),
                      ("Dapagliflozin 10 MG Oral Tablet", ONCE), ("Furosemide 40 MG Oral Tablet", ONCE), ("Aspirin 81 MG Oral Tablet", ONCE),
                      ("Atorvastatin 40 MG Oral Tablet", ONCE), ("Metformin 500 MG Oral Tablet", TWICE)],
        "allergy": ("91936005", "Allergy to penicillin", "Hives")
    },
    {
        "name": ("Ms.", "Denise"), "sex": "female", "born": "1963-09-03", "height": 165, "doctors": ("renner", "marsh"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 645), ("399020009", "Dilated cardiomyopathy", 640), ("40930008", "Hypothyroidism", 3600)],
        "echo": [(640, 20, "LVEF 20%, severely reduced. LV severely dilated with global hypokinesis. Mild RV dysfunction. No LV thrombus seen."),
                 (410, 25, "LVEF 25%, improved from 20%. LV severely dilated. Moderate mitral regurgitation."),
                 (95, 32, "LVEF 32%, improved from 25%. LV moderately dilated. ICD lead seen in the RV. Mild mitral regurgitation.")],
        "stay": (645, 6, "New heart failure"),
        "ecg": "Sinus tachycardia, 108 beats/min. Left bundle branch block.",
        "xray": "Enlarged cardiac silhouette. Interstitial edema. No pneumonia.",
        "weight": [68.9, 68.4, 68.2, 67.8, 67.9, 67.5, 67.4], "pressure": ((104, 66), (98, 62)), "heart": (84, 70), "breaths": (18, 16), "oxygen": (95, 97),
        "labs": [136, 4.4, 100, 25, 18, 0.94, 92, 9.4, 5.9, 4.41, 13.1, 39.6, 13.1, 248, 104, 56, 110, 5.4, 68, 1180, 2.1],
        "others": [("3016-3", "TSH", 2.6, "mIU/L")],
        "medicines": [("Sacubitril 24 MG / Valsartan 26 MG Oral Tablet", TWICE), ("Metoprolol Succinate 100 MG Extended Release Oral Tablet", ONCE), ("Eplerenone 25 MG Oral Tablet", ONCE),
                      ("Empagliflozin 10 MG Oral Tablet", ONCE), ("Torsemide 20 MG Oral Tablet", ONCE), ("Levothyroxine 75 MCG Oral Tablet", ONCE)],
        "allergy": ("716186003", "No known allergy", None)
    },
    {
        "name": ("Mr.", "Hector"), "sex": "male", "born": "1948-01-27", "height": 172, "doctors": ("ellwick", "marsh"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 810), ("433144002", "Chronic kidney disease stage 3", 1900), ("38341003", "Hypertension", 7300),
                      ("90560007", "Gout", 2600)],
        "echo": [(800, 33, "LVEF 33%, reduced. Concentric LV hypertrophy with global hypokinesis. Mild mitral regurgitation."),
                 (430, 30, "LVEF 30%, down from 33%. Global hypokinesis. Moderate left atrial enlargement."),
                 (140, 34, "LVEF 34%, previously 30%. Concentric LV hypertrophy. Mild mitral regurgitation. Normal RV function.")],
        "stay": (145, 5, "Acute on chronic heart failure with worsening kidney function"),
        "ecg": "Sinus rhythm, 78 beats/min. LV hypertrophy with repolarization changes.",
        "xray": "Pulmonary edema. Moderate bilateral pleural effusions. Enlarged cardiac silhouette.",
        "weight": [79.6, 79.2, 79.4, 78.8, 78.5, 78.6, 78.3], "pressure": ((138, 78), (132, 74)), "heart": (74, 66), "breaths": (18, 17), "oxygen": (95, 96),
        "labs": [139, 5.3, 105, 21, 41, 2.02, 98, 8.9, 7.2, 3.88, 11.4, 35.1, 14.6, 198, 88, 38, 172, 5.6, 33, 2260, 2.2],
        "others": [("3084-1", "Uric acid", 7.9, "mg/dL")],
        "medicines": [("Losartan 25 MG Oral Tablet", ONCE), ("Bisoprolol 5 MG Oral Tablet", ONCE), ("Dapagliflozin 10 MG Oral Tablet", ONCE), ("Torsemide 40 MG Oral Tablet", ONCE),
                      ("Allopurinol 100 MG Oral Tablet", ONCE), ("Rosuvastatin 10 MG Oral Tablet", ONCE)],
        "allergy": (None, "Allergy to iodinated contrast", "Rash")
    },
    {
        "name": ("Ms.", "Loretta"), "sex": "female", "born": "1944-11-18", "height": 160, "doctors": ("renner", "tarsley"),
        "diagnoses": [("446221000", "Heart failure with preserved ejection fraction", 765), ("49436004", "Atrial fibrillation", 1500), ("38341003", "Hypertension", 8000), ("414916001", "Obesity", 4000)],
        "echo": [(760, 60, "LVEF 60%, normal. Mild concentric LV hypertrophy. Severe left atrial enlargement. Elevated filling pressures."),
                 (400, 58, "LVEF 58%, normal. Severe left atrial enlargement. Mild tricuspid regurgitation."),
                 (110, 60, "LVEF 60%, normal. Severe left atrial enlargement. Elevated filling pressures. Mild pulmonary hypertension.")],
        "stay": (115, 3, "Heart failure with rapid atrial fibrillation"),
        "ecg": "Atrial fibrillation with a rapid ventricular response, 128 beats/min.",
        "xray": "Mild pulmonary vascular congestion. Small right pleural effusion.",
        "weight": [91.2, 90.6, 90.1, 89.8, 89.1, 88.9, 88.6], "pressure": ((142, 76), (130, 70)), "heart": (92, 76), "breaths": (19, 17), "oxygen": (93, 95),
        "labs": [140, 4.1, 103, 27, 24, 1.08, 104, 9.1, 6.4, 4.35, 12.8, 38.9, 14.1, 212, 81, 52, 126, 5.8, 51, 890, 1.9],
        "medicines": [("Metoprolol Succinate 50 MG Extended Release Oral Tablet", ONCE), ("Spironolactone 25 MG Oral Tablet", ONCE), ("Empagliflozin 10 MG Oral Tablet", ONCE),
                      ("Furosemide 20 MG Oral Tablet", ONCE), ("Apixaban 5 MG Oral Tablet", TWICE), ("Rosuvastatin 5 MG Oral Tablet", ONCE)],
        "allergy": (None, "Allergy to codeine", "Nausea and vomiting")
    },
    {
        "name": ("Mr.", "Raymond"), "sex": "male", "born": "1952-07-30", "height": 180, "doctors": ("ellwick", "tarsley"),
        "diagnoses": [("788950000", "Heart failure with mildly reduced ejection fraction", 380), ("399211009", "History of myocardial infarction", 392), ("53741008", "Coronary artery disease", 1200),
                      ("13645005", "Chronic obstructive pulmonary disease", 2200)],
        "echo": [(690, 52, "LVEF 52%, low normal. No regional wall motion abnormality."),
                 (380, 44, "LVEF 44%, down from 52%. Anterior and apical hypokinesis. No LV thrombus seen."),
                 (85, 46, "LVEF 46%, mildly reduced. Anterior hypokinesis. Normal RV size and function.")],
        "stay": (392, 3, "Anterior myocardial infarction"),
        "ecg": "Sinus rhythm, 92 beats/min. ST-segment elevation in V2 to V4.",
        "xray": "Hyperinflated lungs. No pulmonary edema. Normal cardiac silhouette.",
        "weight": [88.0, 87.7, 87.9, 87.4, 87.2, 87.3, 87.0], "pressure": ((126, 74), (120, 72)), "heart": (72, 62), "breaths": (17, 16), "oxygen": (94, 95),
        "labs": [137, 4.3, 101, 28, 19, 1.05, 99, 9.2, 8.8, 4.91, 14.9, 44.8, 13.6, 236, 58, 41, 133, 5.6, 74, 410, 2.0],
        "medicines": [("Lisinopril 20 MG Oral Tablet", ONCE), ("Metoprolol Succinate 50 MG Extended Release Oral Tablet", ONCE), ("Dapagliflozin 10 MG Oral Tablet", ONCE),
                      ("Aspirin 81 MG Oral Tablet", ONCE), ("Atorvastatin 80 MG Oral Tablet", ONCE), ("Clopidogrel 75 MG Oral Tablet", ONCE), ("Tiotropium 18 MCG Inhalation Capsule", "One inhalation, once a day")],
        "allergy": (None, "Allergy to latex", "Rash")
    },
    {
        "name": ("Ms.", "Gloria"), "sex": "female", "born": "1958-02-14", "height": 168, "doctors": ("renner", "marsh"),
        "diagnoses": [("703272007", "Heart failure with improved ejection fraction", 905), ("38341003", "Hypertension", 3000), ("35489007", "Depression", 2100)],
        "echo": [(900, 25, "LVEF 25%, severely reduced. LV moderately dilated with global hypokinesis. Moderate mitral regurgitation."),
                 (520, 42, "LVEF 42%, improved from 25%. LV mildly dilated. Mild mitral regurgitation."),
                 (130, 55, "LVEF 55%, improved from 42%. Normal LV size. Trace mitral regurgitation. Normal RV function.")],
        "stay": (905, 7, "New heart failure"),
        "ecg": "Sinus tachycardia, 104 beats/min. Nonspecific T-wave changes.",
        "xray": "Pulmonary edema. Enlarged cardiac silhouette.",
        "weight": [72.4, 72.1, 72.3, 72.0, 71.8, 71.9, 71.7], "pressure": ((122, 76), (118, 72)), "heart": (70, 62), "breaths": (15, 14), "oxygen": (97, 98),
        "labs": [141, 4.5, 104, 25, 15, 0.82, 90, 9.6, 5.6, 4.52, 13.6, 40.7, 12.8, 261, 96, 61, 88, 5.3, 78, 120, 2.1],
        "medicines": [("Sacubitril 97 MG / Valsartan 103 MG Oral Tablet", TWICE), ("Carvedilol 25 MG Oral Tablet", TWICE), ("Spironolactone 25 MG Oral Tablet", ONCE),
                      ("Empagliflozin 10 MG Oral Tablet", ONCE), ("Sertraline 50 MG Oral Tablet", ONCE)],
        "allergy": ("716186003", "No known allergy", None)
    },
    {
        "name": ("Mr.", "Marcus"), "sex": "male", "born": "1971-05-09", "height": 183, "doctors": ("ellwick", "tarsley"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 565), ("38341003", "Hypertension", 4200), ("44054006", "Type 2 diabetes mellitus", 1700), ("78275009", "Obstructive sleep apnea", 1300)],
        "echo": [(560, 38, "LVEF 38%, reduced. Concentric LV hypertrophy with global hypokinesis."),
                 (290, 33, "LVEF 33%, down from 38%. LV mildly dilated. Mild mitral regurgitation."),
                 (62, 25, "LVEF 25%, down from 33%. LV moderately dilated. Moderate mitral regurgitation. Dilated IVC.")],
        "stay": (64, 6, "Acute on chronic heart failure"),
        "ecg": "Sinus tachycardia, 106 beats/min. LV hypertrophy.",
        "xray": "Pulmonary edema. Moderate bilateral pleural effusions. Enlarged cardiac silhouette.",
        "weight": [101.8, 103.4, 98.6, 99.1, 100.2, 101.9, 103.6], "pressure": ((132, 84), (142, 90)), "heart": (88, 102), "breaths": (18, 22), "oxygen": (95, 91),
        "labs": [132, 3.5, 94, 30, 34, 1.34, 146, 8.8, 7.9, 4.83, 14.2, 42.9, 14.3, 241, 121, 36, 196, 7.4, 63, 4820, 1.7],
        "medicines": [("Sacubitril 24 MG / Valsartan 26 MG Oral Tablet", TWICE), ("Carvedilol 6.25 MG Oral Tablet", TWICE), ("Spironolactone 25 MG Oral Tablet", ONCE),
                      ("Empagliflozin 10 MG Oral Tablet", ONCE), ("Bumetanide 2 MG Oral Tablet", TWICE), ("Atorvastatin 40 MG Oral Tablet", ONCE), ("Metformin 1000 MG Oral Tablet", TWICE)],
        "allergy": (None, "Intolerance to lisinopril", "Cough")
    },
    {
        "name": ("Ms.", "Priscilla"), "sex": "female", "born": "1966-10-21", "height": 163, "doctors": ("renner", "marsh"),
        "diagnoses": [("84114007", "Heart failure after chemotherapy", 425), ("429087003", "History of breast cancer", 1000)],
        "echo": [(980, 60, "LVEF 60%, normal. Study done before chemotherapy."),
                 (420, 41, "LVEF 41%, down from 60%. Mild global hypokinesis. Normal RV function."),
                 (100, 48, "LVEF 48%, improved from 41%. Normal LV size. Trace mitral regurgitation.")],
        "stay": (425, 3, "New heart failure after chemotherapy"),
        "ecg": "Sinus rhythm, 96 beats/min. Low voltage in the limb leads.",
        "xray": "Mild pulmonary vascular congestion. Chest port in place.",
        "weight": [63.2, 63.0, 63.3, 62.9, 63.1, 62.8, 62.9], "pressure": ((112, 70), (108, 68)), "heart": (82, 72), "breaths": (16, 15), "oxygen": (97, 98),
        "labs": [139, 4.2, 103, 24, 16, 0.86, 94, 9.5, 4.1, 4.24, 12.4, 37.6, 13.9, 187, 112, 58, 102, 5.5, 77, 530, 2.0],
        "medicines": [("Candesartan 8 MG Oral Tablet", ONCE), ("Carvedilol 6.25 MG Oral Tablet", TWICE), ("Dapagliflozin 10 MG Oral Tablet", ONCE), ("Letrozole 2.5 MG Oral Tablet", ONCE)],
        "allergy": (None, "Allergy to paclitaxel", "Flushing")
    },
    {
        "name": ("Mr.", "Stanley"), "sex": "male", "born": "1941-08-25", "height": 170, "doctors": ("ellwick", "marsh"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 725), ("49436004", "Atrial fibrillation", 2700), ("38341003", "Hypertension", 9000), ("266569009", "Benign prostatic hyperplasia", 3100)],
        "echo": [(720, 35, "LVEF 35%, reduced. Global hypokinesis. Severe left atrial enlargement."),
                 (370, 33, "LVEF 33%, similar to 35%. Severe left atrial enlargement. Moderate mitral regurgitation."),
                 (150, 36, "LVEF 36%, similar to 33%. Severe left atrial enlargement. Mild RV dysfunction.")],
        "stay": (155, 4, "Acute on chronic heart failure"),
        "ecg": "Atrial fibrillation, 104 beats/min. Digoxin effect on the ST segments.",
        "xray": "Pulmonary vascular congestion. Enlarged cardiac silhouette. No pneumonia.",
        "weight": [74.8, 74.5, 74.1, 74.3, 73.9, 73.8, 73.6], "pressure": ((118, 64), (114, 62)), "heart": (86, 70), "breaths": (18, 17), "oxygen": (94, 96),
        "labs": [137, 4.7, 101, 26, 27, 1.28, 97, 9.0, 6.1, 4.41, 13.4, 40.3, 14.4, 176, 77, 47, 97, 5.6, 55, 1540, 2.1],
        "others": [("10535-3", "Digoxin level", 0.8, "ng/mL"), ("6301-6", "INR", 2.4, "")],
        "medicines": [("Lisinopril 10 MG Oral Tablet", ONCE), ("Metoprolol Succinate 100 MG Extended Release Oral Tablet", ONCE), ("Bumetanide 1 MG Oral Tablet", ONCE), ("Digoxin 0.125 MG Oral Tablet", ONCE),
                      ("Tamsulosin 0.4 MG Oral Capsule", "One capsule, once a day"), ("Warfarin 5 MG Oral Tablet", ONCE)],
        "allergy": (None, "Allergy to cephalexin", "Rash")
    },
    {
        "name": ("Ms.", "Vivian"), "sex": "female", "born": "1969-12-05", "height": 162, "doctors": ("renner", "tarsley"),
        "diagnoses": [("703272007", "Heart failure with reduced ejection fraction", 615), ("399020009", "Dilated cardiomyopathy", 610), ("87522002", "Iron deficiency anemia", 74)],
        "echo": [(610, 22, "LVEF 22%, severely reduced. LV severely dilated with global hypokinesis. Moderate mitral regurgitation."),
                 (330, 30, "LVEF 30%, improved from 22%. LV moderately dilated. Mild mitral regurgitation."),
                 (73, 31, "LVEF 31%, similar to 30%. LV moderately dilated. Normal RV function.")],
        "stay": (75, 3, "Heart failure with symptomatic anemia"),
        "ecg": "Sinus tachycardia, 112 beats/min. Nonspecific ST-segment changes.",
        "xray": "Mild pulmonary vascular congestion. Enlarged cardiac silhouette.",
        "weight": [70.6, 70.1, 69.7, 69.5, 69.2, 69.0, 68.9], "pressure": ((116, 72), (110, 68)), "heart": (96, 80), "breaths": (18, 16), "oxygen": (96, 98),
        "labs": [138, 4.0, 102, 25, 14, 0.88, 89, 9.1, 6.6, 4.18, 9.8, 31.2, 17.8, 342, 84, 55, 93, 5.5, 77, 1320, 2.0],
        "others": [("2276-4", "Ferritin", 11, "ng/mL")],
        "medicines": [("Enalapril 5 MG Oral Tablet", TWICE), ("Carvedilol 12.5 MG Oral Tablet", TWICE), ("Eplerenone 25 MG Oral Tablet", ONCE), ("Dapagliflozin 10 MG Oral Tablet", ONCE),
                      ("Furosemide 40 MG Oral Tablet", ONCE), ("Ferrous Sulfate 325 MG Oral Tablet", ONCE)],
        "allergy": (None, "Allergy to shellfish", "Hives")
    }
]


def ask(method, path, body=None):
    """Sends one request with curl. Stops with the server's own words when it refuses."""
    command = ["curl", "-sS", "--max-time", "90", "-X", method, SERVER + path, "-H", "Accept: application/fhir+json", "-H", "Cache-Control: no-cache"]
    if body:
        command += ["-H", "Content-Type: application/fhir+json", "--data-binary", "@-"]
    reply = subprocess.run(command, input=json.dumps(body) if body else None, capture_output=True, text=True)
    try:
        answer = json.loads(reply.stdout)
    except ValueError:
        answer = {}
    if answer.get("resourceType") in (None, "OperationOutcome"):
        raise SystemExit("STOPPED. The server replied:\n" + (reply.stdout + reply.stderr)[:1500])
    return answer


def ago(days):
    return (TODAY - datetime.timedelta(days=days)).isoformat()


def words(system, code, text):
    return {"coding": [{"system": system, "code": code, "display": text}], "text": text} if code else {"text": text}


def amount(value, unit):
    return {"value": value, **({"unit": unit} if unit else {})}


def store(resources):
    """Sends records together. The server creates each one, or updates the one with the same ID."""
    label = {"security": [{"system": TERMS + "v3-ActReason", "code": "HTEST", "display": "test health data"}]}
    ask("POST", "", {"resourceType": "Bundle", "type": "transaction", "entry": [
        {"resource": {**one, "meta": label}, "request": {"method": "PUT", "url": one["resourceType"] + "/" + one["id"]}} for one in resources]})


def records(number, person):
    """Builds every record of one patient."""
    patient = f"euvo-test-{number:02d}"
    who, made = {"reference": "Patient/" + patient}, []

    def add(kind, **fields):
        made.append({"resourceType": kind, "id": f"{patient}-{len(made):03d}" if made else patient, **fields})

    def result(code, text, days, **value):
        add("Observation", status="final", subject=who, code=words(LOINC, code, text), effectiveDateTime=ago(days), **value)

    def report(category, code, text, days, conclusion):
        add("DiagnosticReport", status="final", subject=who, category=[words(LOINC, *category)], code=words(LOINC, code, text), effectiveDateTime=ago(days), conclusion=conclusion)

    prefix, given = person["name"]
    add("Patient", active=True, name=[{"use": "official", "prefix": [prefix], "given": [given], "family": "Testpatient"}], gender=person["sex"], birthDate=person["born"],
        identifier=[{"type": words(TERMS + "v2-0203", "MR", "Medical record number"), "value": f"TEST-{number:04d}"}])
    add("CareTeam", status="active", subject=who, participant=[
        {"role": [{"text": role}], "member": {"reference": "Practitioner/euvo-test-" + doctor}, "onBehalfOf": {"reference": "Organization/euvo-test-clinic"}}
        for role, doctor in zip(("Primary care provider", "Cardiologist"), person["doctors"])])
    for code, text, days in person["diagnoses"]:
        add("Condition", subject=who, code=words(SNOMED, code, text), onsetDateTime=ago(days), clinicalStatus={"coding": [{"system": TERMS + "condition-clinical", "code": "active"}]})

    code, text, reaction = person["allergy"]
    add("AllergyIntolerance", patient=who, code=words(SNOMED, code, text), clinicalStatus={"coding": [{"system": TERMS + "allergyintolerance-clinical", "code": "active"}]},
        **({"reaction": [{"manifestation": [{"text": reaction}]}]} if reaction else {}))
    for text, days in (("Influenza, seasonal", 70), ("COVID-19", 84), ("Pneumococcal conjugate", 1100)):
        add("Immunization", status="completed", patient=who, vaccineCode={"text": text}, occurrenceDateTime=ago(days))
    for text, dose in person["medicines"]:
        add("MedicationRequest", status="active", intent="order", subject=who, authoredOn=ago(60), medicationCodeableConcept={"text": text}, dosageInstruction=[{"text": dose}])

    # The hospital stay, with the ECG and the X-ray from its first day.
    days, nights, reason = person["stay"]
    add("Encounter", status="finished", subject=who, period={"start": ago(days), "end": ago(days - nights)}, reasonCode=[{"text": reason}], serviceProvider={"display": HOSPITAL},
        hospitalization={"dischargeDisposition": words(TERMS + "discharge-disposition", "home", "Home")}, **{"class": {"system": TERMS + "v3-ActCode", "code": "IMP"}})
    heart, xray = ("LP29708-2", "Cardiology"), ("LP29684-5", "Radiology")
    report(heart, "11524-6", "12-Lead ECG", days, person["ecg"])
    report(xray, "36643-5", "Chest X-Ray", days, person["xray"])
    for days, value, conclusion in person["echo"]:
        result("10230-1", "Left ventricular ejection fraction", days, valueQuantity=amount(value, "%"), method={"text": "Echocardiogram"})
        report(heart, "42148-7", "Echocardiogram", days, conclusion)

    # Seven sets of home readings, two weeks apart. Each moves from the first value to the last.
    for step, weight in enumerate(person["weight"]):
        days, between = 86 - 14 * step, lambda pair: round(pair[0] + (pair[1] - pair[0]) * step / 6)
        top, bottom = zip(*person["pressure"])
        result("85354-9", "Blood pressure", days, component=[{"code": words(LOINC, "8480-6", "Systolic"), "valueQuantity": amount(between(top), "mmHg")},
                                                             {"code": words(LOINC, "8462-4", "Diastolic"), "valueQuantity": amount(between(bottom), "mmHg")}])
        result("29463-7", "Body weight", days, valueQuantity=amount(weight, "kg"))
        result("8867-4", "Heart rate", days, valueQuantity=amount(between(person["heart"]), "/min"))
        result("9279-1", "Respiratory rate", days, valueQuantity=amount(between(person["breaths"]), "/min"))
        result("2708-6", "Oxygen saturation", days, valueQuantity=amount(between(person["oxygen"]), "%"))
        result("8310-5", "Body temperature", days, valueQuantity=amount((36.8, 36.9, 36.7, 37.0, 36.9, 36.8, 36.9)[step], "Cel"))

    # The labs from 30 days ago.
    labs = [(*lab[:2], value, lab[2]) for lab, value in zip(LABS, person["labs"])]
    value = {text: number for _, text, number, _ in labs}
    red, hemoglobin, hematocrit = value["Red blood cells"], value["Hemoglobin"], value["Hematocrit"]
    labs += [("787-2", "MCV", round(hematocrit / red * 10, 1), "fL"), ("785-6", "MCH", round(hemoglobin / red * 10, 1), "pg"), ("786-4", "MCHC", round(hemoglobin / hematocrit * 100, 1), "g/dL"),
             ("2093-3", "Total cholesterol", round(value["LDL cholesterol"] + value["HDL cholesterol"] + value["Triglycerides"] / 5), "mg/dL"),
             ("8302-2", "Body height", person["height"], "cm")]
    for code, text, number_found, unit in labs + person.get("others", []):
        result(code, text, 30, valueQuantity=amount(number_found, unit))
    return made


store([{"resourceType": "Organization", "id": "euvo-test-clinic", "name": CLINIC}] + [
    {"resourceType": "Practitioner", "id": "euvo-test-" + key, "name": [{"prefix": ["Dr."], "given": [given], "family": family}], "telecom": [{"system": "phone", "value": phone}]}
    for key, (given, family, phone) in DOCTORS.items()])
for number, person in enumerate(PATIENTS, 1):
    made = records(number, person)
    store(made)
    stored = ask("GET", "/Patient/" + made[0]["id"])
    print(f"{number} of {len(PATIENTS)}: {stored['name'][0]['given'][0]} {stored['name'][0]['family']}, {len(made)} records, ID {stored['id']}")
print("DONE. All", len(PATIENTS), "test patients are in the sandbox.")
