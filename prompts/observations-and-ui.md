# Student prompt: heart failure visit summary

Paste everything under the line into an AI session that has a SMART on FHIR starter app open, such as [Smart-App](https://github.com/samoanGuy7/Smart-App). The starter app already signs in to the SMART Health IT sandbox. The prompt below turns it into an app with the shape and content of Euvo: a patient page and relevant medical data, a medication check, a QR code, and a clinician page.

After the first pass is complete, iterate on the output until it matches your needs. 

*Before using this, decide who your app is for and what that person needs to see, then change the prompt to match. Question what the AI returns, check every medical fact, and keep only what can be explained without the AI's help. And please, do not use real patient data for this exercise.*

---

Build a patient-facing SMART on FHIR app that helps a patient with heart failure get ready for a visit. The patient reviews their cardiac history, confirms their medication list, and shares both with their clinician in one QR code.

Context you must keep:

- Static files only. GitHub Pages. No React, no build step, no backend, no new folder.
- Files: `launch.html` starts sign-in. `index.html` is the page after sign-in, and it holds all of the app's styles and code. Write each piece of code once.
- Library already loaded: `https://cdn.jsdelivr.net/npm/fhirclient@3.0.1/bundle/fhir-client.js`. Keep the sign-in flow: `FHIR.oauth2.authorize` in `launch.html`, then `FHIR.oauth2.ready` in `index.html`.
- Patient standalone launch against the SMART Health IT R4 sandbox. The client ID is `my_web_app`. There is no client secret.
- Reads only. The patient's answers are kept beside the record and never change it.
- Scopes: `launch/patient openid fhirUser`, plus a `patient/{resource}.read` scope for each of Patient, Observation, DiagnosticReport, Condition, MedicationRequest, Medication, AllergyIntolerance, Immunization, Encounter, CareTeam, Practitioner, PractitionerRole and Organization.

Data to read, for the signed-in patient only:

- Use the patient ID from the authorized client, not a hardcoded ID. Run the searches at the same time. If one fails, the others must still show.
- Ejection fraction (EF): Observation, LOINC `10230-1`, `18043-0` and `8806-2`.
- Vital signs: blood pressure `85354-9` (systolic `8480-6` and diastolic `8462-4` from `component`), heart rate `8867-4`, respiratory rate `9279-1`, oxygen saturation `59408-5` and `2708-6`, temperature `8310-5`, weight `29463-7`.
- Labs: basic metabolic panel, complete blood count, lipid panel and HbA1c, each test by its LOINC code.
- Studies: DiagnosticReport in the cardiology, radiology and ECG categories, with the written conclusion.
- Medicines: MedicationRequest with `status=active`. Read the Medication it points to when the request has no name.
- Diagnoses, allergies and immunizations: Condition, AllergyIntolerance and Immunization.
- Last admission: the newest Encounter with class `IMP`, `ACUTE` or `NONAC`.
- Primary care provider and cardiologist: CareTeam, then the Practitioner, PractitionerRole and Organization it points to.
- Leave out entries marked `entered-in-error`. Put the newest first.

First page, before sign-in:

- A logo, one line that says what the app is, a headline, and three short steps: review your cardiac data, confirm your medication list, share with a QR code.
- A sign-in button, and a button that opens a fixed list of test patients. Do not search the server for patients or show any patient before sign-in.
- A sentence that says this is a proof of concept with synthetic patients.

Patient page, in plain words and in this order:

1. Name, birth date, age, sex and full medical record number, each on its own line, with the doctors beside them.
2. Allergies, in a red box.
3. EF: the newest number in large type with its date, and a line that shows the trend.
4. Study conclusions, copied word for word from each report.
5. Vital signs: the newest value and the 90-day average, both with units. Weight is the only one with a graph.
6. Labs: each result with its range and the words In Range, High or Low.
7. Diagnoses, last admission and immunizations.
8. Medication check: every active medicine gets three choices, which are Taking, Not Taking and Not Sure. List heart failure medicines first in this order: ACEi/ARB/ARNi, beta blocker, MRA, SGLT2i, diuretic. List the others alphabetically.
9. Share: a button that creates the QR code, and a link to see what the clinician will see.

On a phone, show heart history, medicines and sharing as three screens with a bar at the bottom.

Clinician page, opened by the QR code without sign-in:

- Make it different from the patient page on purpose. Use compact tables, clinical short names and a print button.
- Order: patient and doctors, allergies beside the medicine answers to review, EF beside vital signs, study conclusions, medicines, labs, then last admission, diagnoses and immunizations.
- The vital signs table shows the latest value and the 90-day average, both with units.
- The medicines table shows the drug class, the medicine and dose, the status in the record, and what the patient says. Mark Not Taking and Not Sure for review.

Sharing:

- Build one FHIR document Bundle based on the International Patient Summary. Its first entry is a Composition.
- Store each answer as a MedicationStatement with the status `active`, `not-taken` or `unknown`. Link it to its MedicationRequest, and name the patient as the source.
- Leave out the home address, the phone number and every ID number except the medical record number.
- Encrypt the document in the browser with a new key (`jose` 4.15.5, `dir`, `A256GCM`). Store only the encrypted file on the public demo server `https://api.vaxx.link/api/shl`, with a 24-hour limit.
- Make a SMART Health Link from the file's address and the key, and draw it as a QR code (`qrcodejs` 1.0.0). Keep the key in the part of the link after `#`.

Rules for the information:

- An empty part says what that means. For example: "No allergy is listed. This does not mean you have no allergies."
- A missing detail shows "Not recorded". A part that failed says that it could not be loaded.
- Do not assume that a field exists. FHIR `name` is a list, and dates can be only a year or a month.
- Compare a lab result with its own range first. If it has none, use a general adult range from a source that you name.
- Do not give treatment advice or explain what a result means for the patient. Tell patients not to stop or change a medicine without asking their care team, and to call 911 for chest pain or trouble breathing at rest.
- Keep the token and the answers in `sessionStorage`. Signing out erases both.

UI:

- Semantic HTML, visible labels, readable body text, usable with a keyboard and at a phone width of 320 pixels. Nothing is shown by color alone.
- One accent color on every page. Keep red for allergies, amber for items to review and high results, and green for results in range.
- Loading state while data is in flight. Errors are text, not a blank page.
- Static CSS in the page. No component library.
- Comment each function in plain language: what it requests, which field it reads, and what the student should see.

Also return:

- The files you changed
- The new scope string
- A short test list: sign in again and confirm the identity, open a patient with no data, block one search and confirm that the other parts still show, give all three medicine answers, scan the QR code with a second phone and confirm the answers there, then sign out and confirm that the answers are gone
