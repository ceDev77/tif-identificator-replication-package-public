import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

RESEARCHER_FILE = "data/annotation_sample_original_labels.csv"
SECOND_ANNOTATOR_FILE = "data/annotation_sample_second_annotator.csv"

ID_COLUMN = "sample_id"

RESEARCHER_LABEL_COLUMN = "tif"
SECOND_ANNOTATOR_LABEL_COLUMN = "tif"

TIF_VALUE = 1
NON_TIF_VALUE = 0


def normalize_label(value):
    if pd.isna(value):
        return None

    if isinstance(value, (int, float)):
        value = int(value)

    value = str(value).strip().lower()

    tif_values = {"1", "tif", "yes", "true"}
    non_tif_values = {"0", "non-tif", "non_tif", "no", "false"}

    if value in tif_values:
        return TIF_VALUE

    if value in non_tif_values:
        return NON_TIF_VALUE

    raise ValueError(f"Unknown label value: {value}")


researcher = pd.read_csv(RESEARCHER_FILE)
second_annotator = pd.read_csv(SECOND_ANNOTATOR_FILE)

researcher = researcher[
    [ID_COLUMN, RESEARCHER_LABEL_COLUMN]
].rename(
    columns={RESEARCHER_LABEL_COLUMN: "researcher_label"}
)

second_annotator = second_annotator[
    [ID_COLUMN, SECOND_ANNOTATOR_LABEL_COLUMN]
].rename(
    columns={SECOND_ANNOTATOR_LABEL_COLUMN: "second_annotator_label"}
)

researcher["researcher_label"] = researcher[
    "researcher_label"
].apply(normalize_label)

second_annotator["second_annotator_label"] = second_annotator[
    "second_annotator_label"
].apply(normalize_label)

comparison = researcher.merge(
    second_annotator,
    on=ID_COLUMN,
    how="inner"
)

comparison = comparison.dropna(
    subset=["researcher_label", "second_annotator_label"]
)

comparison["researcher_label"] = comparison[
    "researcher_label"
].astype(int)

comparison["second_annotator_label"] = comparison[
    "second_annotator_label"
].astype(int)

comparison["agreement"] = (
    comparison["researcher_label"]
    == comparison["second_annotator_label"]
)

print("\n=== DATASET INFORMATION ===")
print(f"Researcher annotations: {len(researcher)}")
print(f"Second annotator annotations: {len(second_annotator)}")
print(f"Matched annotations: {len(comparison)}")

print("\n=== LINE-BY-LINE COMPARISON ===")

print(
    comparison[
        [
            ID_COLUMN,
            "researcher_label",
            "second_annotator_label",
            "agreement"
        ]
    ].to_string(index=False)
)

total = len(comparison)
agreements = comparison["agreement"].sum()
disagreements = total - agreements

agreement_percentage = agreements / total

kappa = cohen_kappa_score(
    comparison["researcher_label"],
    comparison["second_annotator_label"]
)

print("\n=== OVERALL AGREEMENT ===")
print(f"Total: {total}")
print(f"Agreements: {agreements}")
print(f"Disagreements: {disagreements}")
print(f"Observed agreement: {agreement_percentage:.2%}")
print(f"Cohen's Kappa: {kappa:.4f}")

cm = confusion_matrix(
    comparison["researcher_label"],
    comparison["second_annotator_label"],
    labels=[NON_TIF_VALUE, TIF_VALUE]
)

tn, fp, fn, tp = cm.ravel()

print("\n=== AGREEMENT MATRIX ===")
print("                         Second annotator")
print("                       non-TIF       TIF")
print(f"Researcher non-TIF       {tn:4d}        {fp:4d}")
print(f"Researcher TIF           {fn:4d}        {tp:4d}")

tif_specific_agreement = (
    2 * tp / (2 * tp + fp + fn)
    if (2 * tp + fp + fn) > 0
    else 0
)

non_tif_specific_agreement = (
    2 * tn / (2 * tn + fp + fn)
    if (2 * tn + fp + fn) > 0
    else 0
)

researcher_tif = (
    comparison["researcher_label"] == TIF_VALUE
).astype(int)

second_tif = (
    comparison["second_annotator_label"] == TIF_VALUE
).astype(int)

researcher_non_tif = (
    comparison["researcher_label"] == NON_TIF_VALUE
).astype(int)

second_non_tif = (
    comparison["second_annotator_label"] == NON_TIF_VALUE
).astype(int)

tif_kappa = cohen_kappa_score(
    researcher_tif,
    second_tif
)

non_tif_kappa = cohen_kappa_score(
    researcher_non_tif,
    second_non_tif
)

print("\n=== CLASS-SPECIFIC AGREEMENT ===")

print("\nTIF:")
print(f"Specific agreement: {tif_specific_agreement:.2%}")
print(f"One-vs-rest Cohen's Kappa: {tif_kappa:.4f}")

print("\nNon-TIF:")
print(f"Specific agreement: {non_tif_specific_agreement:.2%}")
print(f"One-vs-rest Cohen's Kappa: {non_tif_kappa:.4f}")

print("\n=== DISAGREEMENTS ===")

disagreement_rows = comparison[
    ~comparison["agreement"]
]

if len(disagreement_rows) == 0:
    print("No disagreements found.")
else:
    print(
        disagreement_rows[
            [
                ID_COLUMN,
                "researcher_label",
                "second_annotator_label"
            ]
        ].to_string(index=False)
    )

comparison.to_csv(
    "annotation_agreement_comparison.csv",
    index=False
)