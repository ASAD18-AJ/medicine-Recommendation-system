"""Educational reading for the symptom explorer, separate from model inference."""

import csv
from dataclasses import dataclass

from health_model import CONDITION_LABELS, ROOT

MEDLINEPLUS = "https://medlineplus.gov"
NIDDK = "https://www.niddk.nih.gov/health-information"
CDC = "https://www.cdc.gov"


@dataclass(frozen=True)
class Resource:
    text: str
    source: str
    url: str


# Paths from the National Library of Medicine's MedlinePlus topic index and encyclopedia.
MEDLINEPLUS_TOPICS = {
    "AIDS": "hiv.html",
    "Acne": "acne.html",
    "Alcoholic hepatitis": "ency/article/001154.htm",
    "Allergy": "allergy.html",
    "Arthritis": "arthritis.html",
    "Benign paroxysmal positional vertigo": "ency/article/001420.htm",
    "Bronchial Asthma": "asthma.html",
    "Cervical spondylosis": "ency/article/000436.htm",
    "Chicken pox": "chickenpox.html",
    "Chronic cholestasis": "ency/article/000215.htm",
    "Common Cold": "commoncold.html",
    "Dengue": "dengue.html",
    "Diabetes": "diabetes.html",
    "Drug Reaction": "drugreactions.html",
    "Fungal infection": "fungalinfections.html",
    "GERD": "gerd.html",
    "Gastroenteritis": "gastroenteritis.html",
    "Heart attack": "heartattack.html",
    "Hemorrhoids": "hemorrhoids.html",
    "Hepatitis A": "hepatitisa.html",
    "Hepatitis B": "hepatitisb.html",
    "Hepatitis C": "hepatitisc.html",
    "Hypertension": "highbloodpressure.html",
    "Hyperthyroidism": "hyperthyroidism.html",
    "Hypoglycemia": "hypoglycemia.html",
    "Hypothyroidism": "hypothyroidism.html",
    "Impetigo": "impetigo.html",
    "Jaundice": "jaundice.html",
    "Malaria": "malaria.html",
    "Migraine": "migraine.html",
    "Osteoarthritis": "osteoarthritis.html",
    "Paralysis (brain hemorrhage)": "hemorrhagicstroke.html",
    "Peptic ulcer disease": "pepticulcer.html",
    "Pneumonia": "pneumonia.html",
    "Psoriasis": "psoriasis.html",
    "Tuberculosis": "tuberculosis.html",
    "Urinary tract infection": "urinarytractinfections.html",
    "Varicose veins": "varicoseveins.html",
}
CDC_TOPICS = {
    "Hepatitis D": "hepatitis-d/about/index.html",
    "Hepatitis E": "hepatitis-e/about/",
    "Typhoid": "typhoid-fever/about/index.html",
}

GENERAL_OVERVIEW = Resource(
    "Browse MedlinePlus for background on health conditions and symptoms.",
    "MedlinePlus health topics",
    f"{MEDLINEPLUS}/healthtopics.html",
)
GENERAL_DIET = Resource(
    "General nutrition examples include vegetables, fruit, beans and whole grains. "
    "A dietitian can help adapt food choices to individual needs.",
    "MedlinePlus nutrition",
    f"{MEDLINEPLUS}/nutrition.html",
)
GENERAL_ACTIVITY = Resource(
    "Walking and strength activities are examples of general fitness options. "
    "Ask a clinician what level of activity is appropriate while symptoms are active.",
    "CDC physical activity guide",
    f"{CDC}/physical-activity-basics/adding-adults/what-counts.html",
)
GENERAL_CARE = Resource(
    "For real symptoms, bring a list of what you noticed, when it began, and any questions to a health professional.",
    "MedlinePlus guide to doctor visits",
    f"{MEDLINEPLUS}/talkingwithyourdoctor.html",
)
BLEEDING_CARE = Resource(
    "If this reflects real symptoms, blood in the stool should be evaluated. "
    "Get medical help right away for sudden or heavy bleeding or if you feel faint.",
    "NIDDK signs of gastrointestinal bleeding",
    f"{NIDDK}/digestive-diseases/gastrointestinal-bleeding/symptoms-causes",
)

DIABETES_LIVING = f"{NIDDK}/diabetes/overview/healthy-living-with-diabetes"
HEMORRHOIDS = f"{NIDDK}/digestive-diseases/hemorrhoids"
RINGWORM_PREVENTION = f"{CDC}/ringworm/aboutemergingringworm/index.html"

DIET_RESOURCES = {
    "Diabetes": Resource(
        "In diabetes care, the plate method and carbohydrate counting are two ways to plan meals with a care team.",
        "NIDDK diabetes meal planning",
        DIABETES_LIVING,
    ),
    "GERD": Resource(
        "Food triggers can differ from person to person. The NIDDK guide covers common triggers and meal timing.",
        "NIDDK diet and reflux",
        f"{NIDDK}/digestive-diseases/acid-reflux-ger-gerd-adults/eating-diet-nutrition",
    ),
    "Hemorrhoids": Resource(
        "For confirmed hemorrhoids, fiber-rich foods such as beans, fruit and whole grains can make stools easier "
        "to pass. The guide also explains the role of fluids.",
        "NIDDK diet and hemorrhoids",
        f"{HEMORRHOIDS}/eating-diet-nutrition",
    ),
    "Hypertension": Resource(
        "The DASH eating plan emphasizes vegetables, fruit, whole grains and beans, with limits on sodium.",
        "NHLBI DASH eating plan",
        "https://www.nhlbi.nih.gov/health/dash-eating-plan",
    ),
    "Peptic ulcer disease": Resource(
        "NIDDK describes the evidence on food and peptic ulcers and explains when treatment may be needed.",
        "NIDDK diet and peptic ulcers",
        f"{NIDDK}/digestive-diseases/peptic-ulcers-stomach-ulcers/eating-diet-nutrition",
    ),
}
JOINT_FRIENDLY_ACTIVITY = Resource(
    "CDC lists walking, cycling, water exercise and tai chi as examples of joint-friendly activities for arthritis.",
    "CDC activity and arthritis",
    f"{CDC}/arthritis/prevention/",
)
ACTIVITY_RESOURCES = {
    "Arthritis": JOINT_FRIENDLY_ACTIVITY,
    "Diabetes": Resource(
        "Activity can affect blood glucose. A diabetes care team can help plan safe exercise and glucose checks.",
        "NIDDK activity and diabetes",
        DIABETES_LIVING,
    ),
    "Fungal infection": Resource(
        "For gym hygiene, CDC covers showering after exercise, cleaning sports gear and wearing sandals in shared showers.",
        "CDC ringworm prevention",
        RINGWORM_PREVENTION,
    ),
    "Heart attack": Resource(
        "After a confirmed heart attack, cardiac rehabilitation can include supervised exercise and recovery education.",
        "CDC cardiac rehabilitation",
        f"{CDC}/heart-disease/about/cardiac-rehabilitation-treatment.html",
    ),
    "Hemorrhoids": Resource(
        "Physical activity can help with constipation. Ask a clinician which activities are appropriate if symptoms persist.",
        "NIDDK activity and constipation",
        f"{NIDDK}/digestive-diseases/constipation/treatment",
    ),
    "Osteoarthritis": JOINT_FRIENDLY_ACTIVITY,
    "Paralysis (brain hemorrhage)": Resource(
        "After a confirmed stroke, a rehabilitation team can help plan exercises and practice everyday movement.",
        "MedlinePlus stroke rehabilitation",
        f"{MEDLINEPLUS}/strokerehabilitation.html",
    ),
}
CARE_RESOURCES = {
    "Fungal infection": Resource(
        "Some fungal skin infections spread through shared towels or clothes. A clinician can check what is causing a rash.",
        "CDC ringworm basics",
        f"{CDC}/ringworm/about/index.html",
    ),
    "Hemorrhoids": Resource(
        "The care guide covers reducing straining and explains when a clinician may recommend treatment.",
        "NIDDK hemorrhoid care and prevention",
        f"{HEMORRHOIDS}/treatment",
    ),
}


def load_condition_descriptions():
    descriptions = {}
    with (ROOT / "dataset" / "description.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            label = " ".join(row["Disease"].split())
            descriptions[CONDITION_LABELS.get(label, label)] = row["Description"].strip()
    descriptions.update({
        "AIDS": "AIDS is the most advanced stage of HIV infection, when the immune system has been severely weakened.",
        "Hemorrhoids": "Hemorrhoids are swollen veins around the anus or in the lower rectum.",
    })
    return descriptions


def result_resources(result, descriptions):
    condition = result["condition"]
    overview = GENERAL_OVERVIEW
    if condition in descriptions:
        if condition in CDC_TOPICS:
            overview = Resource(descriptions[condition], "CDC condition overview", f"{CDC}/{CDC_TOPICS[condition]}")
        elif condition in MEDLINEPLUS_TOPICS:
            overview = Resource(
                descriptions[condition],
                "MedlinePlus condition overview",
                f"{MEDLINEPLUS}/{MEDLINEPLUS_TOPICS[condition]}",
            )
    care = BLEEDING_CARE if "bloody_stool" in result["symptoms"] else CARE_RESOURCES.get(condition, GENERAL_CARE)
    return {
        "Condition overview": overview,
        "Diet & nutrition": DIET_RESOURCES.get(condition, GENERAL_DIET),
        "Exercise & activity": ACTIVITY_RESOURCES.get(condition, GENERAL_ACTIVITY),
        "Precautions & care": care,
    }
