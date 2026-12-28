# Euvo

Euvo is a patient-facing SMART on FHIR app that helps patients with heart failure review and share their cardiac history before a clinical encounter. It puts their cardiac history, medications, vital signs, and other relevant data into one summary, all shareable with a QR code. The app is a set of static files hosted on GitHub Pages, and its data comes from the SMART Health IT R4 sandbox. Euvo was created during HL7’s Break The Code 2026 Fall Build Sequence and only contains **synthetic patients**. In its current form, it is not appropriate for clinical use.

- **App:** https://acg-informatics.github.io/Euvo/
- **Repository:** https://github.com/acg-informatics/Euvo
- **Demonstration:** https://youtu.be/NEvwesk9S-0

## Launch instructions

| Item | Value |
| --- | --- |
| Open this URL First | `https://acg-informatics.github.io/Euvo/` |
| Sandbox | SMART Health IT R4 sandbox (`launch.smarthealthit.org`). `launch.html` already holds its settings. |
| Launch mode | Patient standalone launch (sandbox launch type `3`) |
| Settings to enter | None |

Steps:

1. Open the first URL on a computer or a phone, then select **Sign In**. The sandbox's own login page opens.
2. Under **Patient**, choose **Abdul Koepp**, then select **Login**. The password is already filled in, and it is not a real one for this demonstration.
3. Approve access on the next sandbox page.
4. **Success:** Euvo shows **My Heart Record** with the patient's name, birth date and record number (MRN), followed by doctors, allergies and cardiac history.
5. Under **Check My Medicines**, mark each medicine Taking, Not Taking or Not Sure.
6. Under **Share**, select **Create QR Code**. Scan it with a second phone, or select **See What The Clinician Sees**.
7. Select **Sign Out**, which erases the answers from the browser.

Anyone can change the patient data inside the sandbox, so Abdul Koepp's heart failure data could be missing. If it is, select **Review a Test Patient** on the first page and pick one of the ten test patients. The sandbox also deletes added data overnight. If the test patients are missing too, run `python3 add-synthetic-patient-data.py` from a copy of this repository, which restores all of it. If sign-in fails, open the first URL in a new tab and try once more.

## Requirement 1: Working App and Clear Purpose

**Who This Is For:** Patients with heart failure who are getting ready for a clinical encounter.

**Problem:** The long list of disparate pieces of information heart failure patients and their clinical teams need to review can add frustration to the clinical encounter. This is exacerbated when meeting new providers or returning to one's usual clinical team after being hospitalized at another medical facility that does not have an interoperable electronic health record system. As a result, key pieces of information may be unavailable during the office visit, reducing the effectiveness of the clinical encounter and burdening the patient and their medical teams with medical decision making via telehealth encounters, excess financial burden from repeat testing, and reduced patient satisfaction.

**What The Patient Can Do:**

- Review their cardiac history and additional relevant findings on one page. The app shows the patient's ejection fraction (EF) and its trend, the conclusion of each study, vital signs with 90-day averages, a weight graph, labs marked with helpful ranges (In Range, High or Low), previous diagnoses, details from their last hospital admission, immunization history, allergies, and their primary care and cardiology providers.
  
- Mark each active outpatient medicine as: Taking, Not Taking or Not Sure, (with heart failure medicines listed first).

- Put the record and those answers in one QR code for the care team to review in real time.

**Changes from the starter app:** the starter signs in, shows the record in five lists, and creates a health link. Euvo makes the following modifications:

- **Medication Reconciliation:** The patient's answers about whether they're taking their currently prescribed medications are delivered to their clinician, flagging what drugs should be reviewed during the encounter.
- **Cardiac History:** The initial application did not prioritize data relevant to what a heart failure patient or clinician would desire. Euvo adds the EF trend, study conclusions, vital signs, labs with ranges, the last admission and clinical care team (PCP, cardiologist).
- **Clinician View:** The starter app opens a general viewer. Euvo's QR code opens its own page for clinicians, offering a tighter, clinically oriented representation of the data to help facilitate a productive medical encounter.
- **Less Data Shared, For Less Time:** The starter app shared the full patient entry with no end date. Euvo leaves out information like the patient's home address and phone number, and the QR code link is set to expire after 24 hours.
- **Test Patients and New Layout:** Because anyone can modify the contents of the patients within the sandbox, and the contents of the default patient list on the sandbox login page may fluctuate, Euvo lists ten synthetic test patients who were made for this project. They display what Euvo would show for a patient with heart failure. The list is written in the app, so no patient is searched for or shown from the sandbox before sign-in.

## Requirement 2: FHIR Data Retrieval and Use

**Sandbox:** `https://launch.smarthealthit.org/v/r4/sim/…/fhir` (FHIR R4, synthetic data).

| Resource | Requests (all GET) | Used for |
| --- | --- | --- |
| Patient | `Patient/{id}` | Name, birth date, sex, record number |
| Observation | `Observation?patient={id}&code={LOINC codes}&_count=100`, `Observation?patient={id}&_sort=-date&_count=200` | EF, vital signs, labs, other recent results |
| DiagnosticReport | `DiagnosticReport?patient={id}&category={LOINC and HL7 codes}&_sort=-date&_count=100` | Conclusions of echocardiograms, ECGs, X-rays and other studies |
| Condition | `Condition?patient={id}&_count=100` | Diagnosis history |
| MedicationRequest, Medication | `MedicationRequest?patient={id}&status=active&_count=100`, `Medication/{id}` | Active medicines and doses |
| AllergyIntolerance | `AllergyIntolerance?patient={id}&_count=100` | Allergies and reactions |
| Immunization | `Immunization?patient={id}&_count=100` | Vaccines and their dates |
| Encounter | `Encounter?patient={id}&class=IMP,ACUTE,NONAC&_sort=-date&_count=20`, `Encounter?patient={id}&_sort=-date&_count=20` | Last admission, most recent visit |
| CareTeam | `CareTeam?patient={id}&_count=20` | Who the PCP and Cardiologist are |
| Practitioner, PractitionerRole, Organization | Read by the ID in the reference, such as `Practitioner/{id}` | Doctors' names, clinics and phone numbers |

`{id}` is `client.patient.id`, which the sandbox gives Euvo at sign-in. Every search includes it, so only that patient's data comes back.

**How the Resources Relate:** Every diagnosis, result, report, medicine, allergy and visit points to its patient. A MedicationRequest may point to a Medication that holds the name, and a CareTeam points to doctors, who lead to their clinics. Euvo follows those links to show names in place of ID numbers.

**How the Data Is Used:** Entries marked as mistakes are removed and the newest come first. Euvo then draws the EF trend and the weight graph, works out the 90-day averages and compares each lab result with its reference range. It reads the record and analyzes the data, but never changes it.

**Code:** All requests are in `index.html`. `loadRecord()` and `search()` load the record, and `findDoctors()` follows the care team. No request for patient data is made before sign-in. The LOINC codes and report categories are listed in part 1 of the script.

## Requirement 3: SMART Workflow and Settings

Library: [`fhirclient.js` 3.0.1](https://docs.smarthealthit.org/client-js/), loaded from jsDelivr.

| Component | In this app |
| --- | --- |
| Launch type | **Patient standalone.** The patient starts from Euvo, with no hospital system open. The launch type is the `3` at the start of `options` in `launch.html`. The server address comes from that page, and the patient comes from sign-in. |
| FHIR server base URL (`iss`) | `https://launch.smarthealthit.org/v/r4/sim/{options}/fhir`. The library adds `/.well-known/smart-configuration` to it to find where to sign in and where to get a token. |
| Client ID | `my_web_app`, the public name of the app. Euvo has **no client secret**, because code in a browser cannot keep one. An access token is different: it is a temporary pass that the sandbox gives after sign-in. |
| Scopes | `launch/patient` asks which patient was chosen, and `openid fhirUser` identifies who signed in. The rest let Euvo read one kind of data each: `patient/Patient.read`, `patient/Condition.read`, `patient/Observation.read`, `patient/DiagnosticReport.read`, `patient/AllergyIntolerance.read` and `patient/Immunization.read` for the record; `patient/MedicationRequest.read` and `patient/Medication.read` for medicines and their names; `patient/Encounter.read` for the hospital stay; `patient/CareTeam.read`, `patient/Practitioner.read`, `patient/PractitionerRole.read` and `patient/Organization.read` for the doctors. The server may grant fewer. A refused part says that it could not be loaded, and the others still show. |
| Redirect URI | `index.html` in this repository, where the sandbox sends the browser back with the code. A real server must match this address to the registered one, so that the code cannot go to another site. |
| Starting authorization | `launch.html` calls `FHIR.oauth2.authorize()`, which sends the browser to the sandbox with these settings and a one-time check value (PKCE). |
| Completing authorization | `start()` in `index.html` calls `FHIR.oauth2.ready()`. It trades the code and the matching PKCE value for an access token and the patient ID, and returns a client that adds the token to every FHIR request. |

**How the Steps Connect:** `launch.html` sends the patient to the sandbox to approve access. The sandbox returns to `index.html` with a short-lived code, which Euvo trades for an access token and the patient ID. Every FHIR request after that carries the token. The diagram below shows each step.

## Requirement 4: Accurate and understandable information

- Dates are written out, numbers keep their units, and medical codes appear as words when the record has them. Weight is in pounds and kilograms, and temperature is in °F.
- An empty part says what that means. For example, if no allergy is present in the record, Euvo says *"No allergy is listed. This does not mean you have no allergies."*
- A missing detail shows "Not recorded", such as a dose, a record number, or one lab in a panel.
- If the server does not send one part, that part says it could not be loaded while the others still show.
- A study conclusion is copied word for word from its report. If a report has none, Euvo says "No conclusion is written in this report."
- If only one EF result is present, or no weight was recorded in the last 90 days, a sentence explains why no trend or graph is drawn.
- A lab result's own range is used when it has one. If not, Euvo uses general adult ranges from MedlinePlus ([BMP](https://medlineplus.gov/ency/article/003462.htm), [CBC](https://medlineplus.gov/ency/article/003642.htm), [cholesterol](https://medlineplus.gov/cholesterollevelswhatyouneedtoknow.html), [HbA1c](https://medlineplus.gov/lab-tests/hemoglobin-a1c-hba1c-test/), [vital signs](https://medlineplus.gov/ency/article/002341.htm), [oxygen](https://medlineplus.gov/lab-tests/pulse-oximetry/)) and [Cleveland Clinic](https://my.clevelandclinic.org/health/diagnostics/22980-rdw-blood-test) for RDW. A result that cannot be compared says "No range to compare."
- **Limitations shown to the user:** Euvo shows only what this sandbox sends, so care at another hospital may be missing. It also does not explain what a result means for the patient.

## Requirement 5: Responsible Development

- **Synthetic Data:** Every patient presented by this application is **synthetic**. Abdul Koepp is one of the sandbox's own patients, and synthesized heart failure data was added to his record for this project. The ten test patients were made for this project, have the last name Testpatient, and carry the FHIR label for test data (`HTEST`). No real patient information was entered into this tool.
- **Secret Protection:** The repository holds no passwords, secrets or tokens. The access token stays in the browser tab's `sessionStorage`, and **Sign Out** erases it along with the patient's answers. The summary is encrypted in the browser, and its key stays in the part of the link after `#`. Browsers never send that part to a server.
- **Limitations:** Euvo reads one sandbox and up to 100 entries of most kinds, and it shows the 20 newest studies. Heart failure medicines are found by name from a list in `index.html`. The lab ranges are general, and a clinician may set a different goal. Anyone who scans the QR code can open the summary, and the public health link server is a demo that must not hold real health information. Euvo gives no treatment advice, and it tells patients not to stop or change a medicine without asking their care team. It also directs them to call 911 if they experience chest pain or shortness of breath at rest instead of waiting for a medical appointment.

## Requirement 6: Kill the Clipboard feature

Instead of recording medical history, medications, and allergies using paper and a clipboard, the patient shows one QR code to share their pertinent information.

**What Euvo Shares:** Cardiac history, diagnostic study conclusions, allergies, medicines and current adherence, immunizations, vital signs, labs, and medical care team members. The patient reviews this information before the code is made, and can see what their provider will see before sharing it.

**How it Works:** `summaryBundle()` puts the record and the answers in one FHIR document based on the [International Patient Summary](https://hl7.org/fhir/uv/ips/). Each answer is stored as a MedicationStatement with the status `active`, `not-taken` or `unknown`. `createHealthLink()` encrypts the document, stores it on a public demo server and puts its address and key in a [SMART Health Link](https://hl7.org/fhir/uv/smart-health-cards-and-links/links-specification.html), which is drawn as the QR code.

**What the Recipient Opens:** Euvo's clinician view. It starts with the patient's name, birth date, age, sex, MRN and doctors, followed by allergies and the medicine answers to review. The EF and vital signs come next, then the study conclusions, the medicines with the patient's answer beside each one, and the labs. The last admission, diagnosis history and immunizations are at the end.

**What Works Now:** Creating, encrypting, storing and opening the summary, with a 24-hour limit.

**Future Improvements:** More robust clinician interface for ambulatory patient monitoring and triage, validation of the patient summary against the HL7 IPS FHIR Implementation Guide.

## Files

| File | Purpose |
| --- | --- |
| `launch.html` | Sends the patient to the sandbox with `FHIR.oauth2.authorize()`. |
| `index.html` | The app: the patient view, the clinician view and the test patient list. The sandbox returns here after sign-in. |
| `add-synthetic-patient-data.py` | Adds Abdul Koepp's (a synthetic patient) heart failure data and the ten test patients to the sandbox. The app does not need this to run, but it will add data necessary to fully demonstrate the utility of the app. |
| `health.html` | From the starter app. Checks that the site is being served. |
| `launch/` | From the starter app, not used by Euvo. |
| `prompts/observations-and-ui.md` | The starter app's prompt, now revised to create an app with the general shape of Euvo. The app does not this prompt to function. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

## Diagram

```mermaid
sequenceDiagram
  autonumber
  actor P as Patient
  participant L as launch.html
  participant S as SMART sandbox sign-in
  participant E as index.html
  participant F as FHIR server (R4)
  participant V as api.vaxx.link
  actor C as Clinician

  P->>L: Select Sign In
  L->>S: authorize() with client ID, scopes, redirect URI
  S-->>P: Show the patient list, then the permissions
  P->>S: Choose the patient and approve
  S->>E: Redirect with a short-lived code
  E->>S: ready() trades the code
  S-->>E: Access token and patient ID
  E->>F: Searches for that patient, with the token
  F-->>E: Record

  Note over P,V: Share
  P->>E: Mark medicines, Create QR Code
  E->>E: Build and encrypt the summary
  E->>V: Store the encrypted file
  E-->>P: QR code with the address and key

  Note over E,C: Clinic
  C->>E: Scan the code
  E->>V: Ask for the encrypted file
  V-->>E: Encrypted file
  E-->>C: Record beside the patient's answers
```

## Publishing a copy

Fork this repository and keep `.nojekyll`. Under **Settings**, then **Pages**, deploy from the `main` branch and the root folder. The app opens at `https://<owner>.github.io/<repository>/` a few minutes later.

## Acknowledgements:
Austin Griffin (acg-informatics) created Euvo while participating in HL7 International's Break the Code 2026 Fall Build sequence, a program that helps students improve their knowledge and skills related to the HL7 FHIR standard via education and hands-on app development. HL7 International provided the fundamental structure of the app via the Smart-App repository created by [samoanGuy7](https://github.com/samoanGuy7/Smart-App). Further modifications were created with the assistance of Claude Code (Opus 5.6).

Follow the link to learn more about the HL7 Break the Code Initiative: [Break the Code](https://info.hl7.org/break-the-code)

Icons: [Lucide](https://lucide.dev), ISC License.

Font: [Inter](https://rsms.me/inter/), SIL Open Font License.

Encryption: [jose](https://github.com/panva/jose) 4.15.5 by Filip Skokan, MIT License.

QR code: [QRCode.js](https://github.com/davidshimjs/qrcodejs) 1.0.0 by davidshimjs, MIT License.

## References:
[SMART App Launch](https://hl7.org/fhir/smart-app-launch/) | [FHIR R4](https://hl7.org/fhir/R4/) | [International Patient Summary](https://hl7.org/fhir/uv/ips/) | [SMART Health Links](https://hl7.org/fhir/uv/smart-health-cards-and-links/links-specification.html) | [FhirClient](https://docs.smarthealthit.org/client-js/)

Lab Standards:
[BMP](https://medlineplus.gov/ency/article/003462.htm) | [CBC](https://medlineplus.gov/ency/article/003642.htm) | [Cholesterol](https://medlineplus.gov/cholesterollevelswhatyouneedtoknow.html) | [HbA1c](https://medlineplus.gov/lab-tests/hemoglobin-a1c-hba1c-test/) | [Vital Signs](https://medlineplus.gov/ency/article/002341.htm) | [Oxygen Saturation](https://medlineplus.gov/lab-tests/pulse-oximetry/) | [RDW](https://my.clevelandclinic.org/health/diagnostics/22980-rdw-blood-test) 

