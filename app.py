import streamlit as st
import pandas as pd

st.title("💊 Clinical Medication Safety Decision Support System")
st.caption("Prototype clinical decision support tool for identifying high-risk medication interactions, allergy conflicts, and patient-specific risks.")

# -----------------------------
# Demo reference data
# -----------------------------
DRUG_INTERACTIONS = {
    frozenset(["warfarin", "aspirin"]): {
        "severity": "High",
        "message": "Increased bleeding risk when warfarin is used with aspirin."
    },
    frozenset(["lisinopril", "spironolactone"]): {
        "severity": "High",
        "message": "Combined use may increase potassium and risk of hyperkalemia."
    },
    frozenset(["metformin", "contrast dye"]): {
        "severity": "Medium",
        "message": "Use caution around contrast exposure due to lactic acidosis risk in some patients."
    },
    frozenset(["ibuprofen", "prednisone"]): {
        "severity": "Medium",
        "message": "May increase gastrointestinal irritation or ulcer risk."
    },
    frozenset(["insulin", "metformin"]): {
        "severity": "Medium",
        "message": "Combination may increase hypoglycemia risk and requires blood glucose monitoring."
    },
    frozenset(["atorvastatin", "clarithromycin"]): {
        "severity": "High",
        "message": "May increase statin concentration and risk of muscle toxicity."
    },
    frozenset(["warfarin", "ibuprofen"]): {
        "severity": "High",
        "message": "May significantly increase bleeding risk."
    },
    frozenset(["lisinopril", "ibuprofen"]): {
        "severity": "Medium",
        "message": "May reduce antihypertensive effect and worsen kidney function in some patients."
    }
}
ALLERGY_MATCHES = {
    "penicillin": ["amoxicillin", "ampicillin", "penicillin"],
    "sulfa": ["sulfamethoxazole", "trimethoprim-sulfamethoxazole"],
    "nsaid": ["ibuprofen", "naproxen", "aspirin"],
}

CONDITION_RISKS = {
    "kidney disease": {
        "metformin": "Use caution in renal impairment; renal function review may be needed.",
        "ibuprofen": "NSAIDs may worsen kidney function.",
    },
    "heart failure": {
        "ibuprofen": "NSAIDs may worsen fluid retention in heart failure.",
        "pioglitazone": "May worsen edema or heart failure symptoms.",
    },
    "pregnancy": {
        "warfarin": "Avoid in pregnancy due to fetal risk.",
        "lisinopril": "ACE inhibitors are generally avoided in pregnancy.",
    },
}

HIGH_RISK_MEDS = {
    "warfarin": "High-alert anticoagulant requiring close monitoring.",
    "insulin": "High-alert medication with hypoglycemia risk.",
    "opioid": "High-alert class with sedation and respiratory depression risk.",
}


def normalize_items(text: str):
    if not text.strip():
        return []
    return [item.strip().lower() for item in text.split(",") if item.strip()]


def check_interactions(medications):
    alerts = []
    for i in range(len(medications)):
        for j in range(i + 1, len(medications)):
            pair = frozenset([medications[i], medications[j]])
            if pair in DRUG_INTERACTIONS:
                info = DRUG_INTERACTIONS[pair]
                alerts.append({
                    "Type": "Drug-Drug Interaction",
                    "Severity": info["severity"],
                    "Item": f"{medications[i]} + {medications[j]}",
                    "Message": info["message"],
                })
    return alerts


def check_allergies(medications, allergies):
    alerts = []
    for allergy in allergies:
        matched_drugs = ALLERGY_MATCHES.get(allergy, [])
        for med in medications:
            if med in matched_drugs:
                alerts.append({
                    "Type": "Allergy Alert",
                    "Severity": "High",
                    "Item": med,
                    "Message": f"Medication may conflict with reported {allergy} allergy.",
                })
    return alerts


def check_conditions(medications, conditions):
    alerts = []
    for condition in conditions:
        med_map = CONDITION_RISKS.get(condition, {})
        for med in medications:
            if med in med_map:
                alerts.append({
                    "Type": "Condition-Based Risk",
                    "Severity": "Medium",
                    "Item": med,
                    "Message": med_map[med],
                })
    return alerts


def check_age_risk(age, medications):
    alerts = []
    if age >= 65:
        for med in medications:
            if med in ["ibuprofen", "warfarin", "opioid"]:
                alerts.append({
                    "Type": "Age-Based Risk",
                    "Severity": "Medium",
                    "Item": med,
                    "Message": "Older adults may have higher adverse event risk with this medication.",
                })
    return alerts


def check_high_alert_meds(medications):
    alerts = []
    for med in medications:
        if med in HIGH_RISK_MEDS:
            alerts.append({
                "Type": "High-Alert Medication",
                "Severity": "High",
                "Item": med,
                "Message": HIGH_RISK_MEDS[med],
            })
    return alerts


def summarize_risk(alerts):
    if not alerts:
        return "Low"
    severities = [a["Severity"] for a in alerts]
    if "High" in severities:
        return "High"
    return "Medium"


# -----------------------------
# UI
# -----------------------------
st.title("💊 Medication Safety Alert System")
st.caption("Demo clinical decision support prototype for identifying medication-related risk signals.")

with st.sidebar:
    st.header("Patient Input")
    patient_name = st.text_input("Patient Name", placeholder="Enter patient name")
    age = st.number_input("Age", min_value=0, max_value=120, value=45)
    medications_text = st.text_area(
        "Current Medications",
        placeholder="Example: warfarin, aspirin, metformin"
    )
    allergies_text = st.text_input(
        "Allergies",
        placeholder="Example: penicillin, nsaid"
    )
    conditions_text = st.text_input(
        "Conditions",
        placeholder="Example: kidney disease, pregnancy"
    )
    analyze = st.button("Analyze Safety", use_container_width=True)

medications = normalize_items(medications_text)
allergies = normalize_items(allergies_text)
conditions = normalize_items(conditions_text)

if analyze:
    alerts = []
    alerts.extend(check_interactions(medications))
    alerts.extend(check_allergies(medications, allergies))
    alerts.extend(check_conditions(medications, conditions))
    alerts.extend(check_age_risk(age, medications))
    alerts.extend(check_high_alert_meds(medications))

    # 🚨 CRITICAL ALERT (NEW)
    if any(a["Severity"] == "High" for a in alerts):
        st.error("🚨 CRITICAL ALERT: High-risk drug interaction detected. Immediate clinical review required.")

    risk_level = summarize_risk(alerts)

    col1, col2, col3 = st.columns(3)
    col1.metric("Patient", patient_name if patient_name else "Not provided")
    col2.metric("Medication Count", len(medications))
    col3.metric("Overall Risk", risk_level)

    st.subheader("Safety Summary")
    if risk_level == "High":
        st.error("High-risk medication profile detected. Review alerts before proceeding.")
    elif risk_level == "Medium":
        st.warning("Moderate risk profile detected. Clinical review recommended.")
    else:
        st.success("No major rule-based alerts detected in current input.")

    st.subheader("Detected Alerts")
    if alerts:
        df_alerts = pd.DataFrame(alerts)
        st.dataframe(df_alerts, use_container_width=True, hide_index=True)
    else:
        st.info("No alerts found based on the current demo rules.")

    st.subheader("Suggested Clinical Review Points")
    review_points = []
    if alerts:
        review_points.append("Confirm medication list accuracy and dosage details.")
        review_points.append("Verify whether risks are already being monitored clinically.")
        review_points.append("Assess whether safer alternatives or extra monitoring are appropriate.")
    else:
        review_points.append("Continue routine medication reconciliation and monitoring.")

    for point in review_points:
        st.write(f"- {point}")

else:
    st.info("Enter patient data in the sidebar and click 'Analyze Safety'.")

    st.subheader("Demo Example")
    st.code(
        """Patient Name: Jane Doe
Age: 68
Current Medications: warfarin, aspirin, ibuprofen
Allergies: nsaid
Conditions: kidney disease"""
    )

    st.subheader("What this prototype demonstrates")
    st.write("- Rule-based drug-drug interaction alerts")
    st.write("- Allergy conflict checks")
    st.write("- Condition-specific medication warnings")
    st.write("- Simple patient-level risk stratification")

st.markdown("---")
st.caption("Educational prototype only. Not for real clinical decision-making.")
