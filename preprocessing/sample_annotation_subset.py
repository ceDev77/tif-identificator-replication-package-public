import pandas as pd

INPUT_CSV = "data/labeled_dataset.csv"

OUTPUT_BLIND = "data/annotation_sample_blind.csv"
OUTPUT_WITH_LABELS = "data/annotation_sample_original_labels.csv"

LABEL_COLUMN = "tif"
ID_COLUMN = "id"

TIF_VALUE = 1
NON_TIF_VALUE = 0

N_TIF = 50
N_NON_TIF = 50

RANDOM_SEED = 43

df = pd.read_csv(INPUT_CSV)

tif = df[df[LABEL_COLUMN] == TIF_VALUE]
non_tif = df[df[LABEL_COLUMN] == NON_TIF_VALUE]

if len(tif) < N_TIF:
    raise ValueError(
        f"Not enough TIF samples. Required: {N_TIF}, available: {len(tif)}"
    )

if len(non_tif) < N_NON_TIF:
    raise ValueError(
        f"Not enough non-TIF samples. Required: {N_NON_TIF}, available: {len(non_tif)}"
    )

sample_tif = tif.sample(
    n=N_TIF,
    random_state=RANDOM_SEED
)

sample_non_tif = non_tif.sample(
    n=N_NON_TIF,
    random_state=RANDOM_SEED
)

sample = pd.concat([sample_tif, sample_non_tif])

sample = sample.sample(
    frac=1,
    random_state=RANDOM_SEED
).reset_index(drop=True)

sample.insert(0, "sample_id", range(1, len(sample) + 1))

sample.to_csv(
    OUTPUT_WITH_LABELS,
    index=False
)

blind_sample = sample.drop(columns=[LABEL_COLUMN])

blind_sample.to_csv(
    OUTPUT_BLIND,
    index=False
)

print(f"- Without labels: {OUTPUT_BLIND}")
print(f"- With labels: {OUTPUT_WITH_LABELS}")

print("\nSample distribution:")
print(sample[LABEL_COLUMN].value_counts())