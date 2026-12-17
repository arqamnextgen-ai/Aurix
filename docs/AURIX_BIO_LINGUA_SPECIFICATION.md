# AURIX Bio-Lingua: Animal & Infant Communication Intelligence Specification

## 1. Executive Summary & Epistemic Scope
AURIX Bio-Lingua is an experimental, research-grounded bioacoustic and behavioral intelligence engine. It analyzes acoustic feature distributions from animal vocalizations (canine, feline, bovine, equine, avian) and infant crying/vocalizations (0–12 months) to infer probabilistic behavioral categories, distress levels, and communicative cues.

> [!IMPORTANT]
> **Scientific Integrity Boundary**: Bio-Lingua **never** claims to translate animal communication or prelinguistic infant crying into literal human sentences. It maps measurable acoustic features (F0 fundamental frequency, pitch contour, intensity envelope, repetition rate, harmonics-to-noise ratio) to validated ethograms and pediatric literature.

---

## 2. Animal Communication Architecture
- **Module**: [`aurix/biolingua/animal_behavior.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/biolingua/animal_behavior.py)
- **Supported Taxa**:
  - **Canine (*Canis familiaris*)**: Distress/Separation barking, Territorial/Warning growling, Play excitation, Alert vigilance.
  - **Feline (*Felis catus*)**: High-frequency solicitation meow, Aggressive/Defensive hissing, Distress yowl, Affiliative purring.
  - **Bovine (*Bovinae*)**: Calving/separation distress lowing, Herd contact lowing.
  - **Equine (*Equus caballus*)**: High-valence whinny alarm/contact, Low-frequency nicker greeting.
  - **Avian**: Predator mobbing/alarm chirps, Conspecific harmonic song.
- **Timestamped Evidence Tracing**: Outputs explicit start and end audio offsets for every acoustic cue.
- **Veterinary Safety Interlock**: Flags acoustic markers of distress, pain, or abnormal frequency distributions, recommending clinical veterinary consultation.

---

## 3. Infant Vocalization Architecture
- **Module**: [`aurix/biolingua/infant_vocalization.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/biolingua/infant_vocalization.py)
- **Age-Aware Developmental Normalization**:
  - Neonate (0–1 month): Baseline $F_0 \approx 450$ Hz.
  - Early Infant (1–3 months): Baseline $F_0 \approx 420$ Hz.
  - Transitional (3–6 months): Baseline $F_0 \approx 380$ Hz.
  - Prelinguistic (6–12 months): Baseline $F_0 \approx 340$ Hz.
- **Validated Behavioral Categories**:
  - `hunger_rhythmic`: Cyclic rise-fall contours with regular respiratory pauses.
  - `pain_discomfort`: Sudden onset, prolonged expiratory breath, hyperphonation ($F_0 > 850$ Hz).
  - `tired_fatigued`: Low-intensity descending pitch with intermittent whimpering.
  - `cooing_affiliative`: Low-stress vowel harmonic resonances.
  - `overstimulated_fussy`: Irregular pacing and transitional restlessness.
- **Pediatric Caregiver Checklist & Escalation**: Prompts caregivers to check for hair tourniquets, abdominal colic, diaper status, and temperature.
- **Multilingual Support**: Explanations available in English, Spanish, French, German, Japanese, and Hindi.

---

## 4. Zero-Retention Privacy Architecture
- **Module**: [`aurix/biolingua/privacy_timeline.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/biolingua/privacy_timeline.py)
- **Zero-Retention Default**: No audio bytes or extracted feature vectors are stored without explicit affirmative consent (`consent: true`).
- **Caregiver Timeline**: Consenting users can track observations chronologically to identify behavioral trends.
- **Instant Memory Purging**: `POST /api/biolingua/timeline/purge` permanently deletes all stored records.
