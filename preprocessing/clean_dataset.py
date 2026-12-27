import pandas as pd
import re

LOW_SIGNAL_TEMPLATE_SECTIONS = {
    'what version of home assistant core has the issue?',
    'what was the last working version of home assistant core?',
    'what type of installation are you running?',
    'link to integration documentation on our website',
    'example yaml snippet',
    'diagnostics information',
    'anything in the logs that might be useful for us?',
    'additional information'
}

def remove_low_signal_template_sections(text):
    section_pattern = re.compile(r'^###\s+(.+?)\s*$', flags=re.M)
    matches = list(section_pattern.finditer(text))

    if not matches:
        return text

    parts = [text[:matches[0].start()]]

    for idx, match in enumerate(matches):
        heading = match.group(1).strip().lower()
        heading_clean = heading.replace('?', '')
        low_signal_clean = [s.replace('?', '') for s in LOW_SIGNAL_TEMPLATE_SECTIONS]

        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)

        if heading_clean not in low_signal_clean:
            parts.append(text[start:end])

    return '\n'.join(parts)

def clean_issue_text(text):
    if pd.isna(text):
        return ""
    text = str(text)

    text = re.sub(r'<details\b[^>]*>.*?</details>', ' ', text, flags=re.I | re.S)
    text = re.sub(r'Hey there @.*?Thanks!', ' ', text, flags=re.I | re.S)
    text = re.sub(r"There hasn't been any activity on this issue recently.*?contributions\.", ' ', text, flags=re.I | re.S)

    text = remove_low_signal_template_sections(text)

    text = re.sub(r'```.*?```', ' [CODE_BLOCK] ', text, flags=re.DOTALL)
    text = re.sub(r'`.*?`', ' [INLINE_CODE] ', text)

    text = re.sub(r'_No response_', ' ', text, flags=re.IGNORECASE)

    text = re.sub(r'http[s]?://\S+', ' ', text)
    text = re.sub(r'<.*?>', ' ', text, flags=re.DOTALL)

    text = re.sub(r'^###\s+', '', text, flags=re.M)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip().lower()

input_path = 'data/labeled_dataset.csv'
df = pd.read_csv(input_path)

df['title_clean'] = df['title'].apply(clean_issue_text)
df['body_clean'] = df['body'].apply(clean_issue_text)
df['comments_text_clean'] = df['comments_text'].apply(clean_issue_text) 

df['text_features_clean'] = (
    df['title_clean'] + " " +
    df['body_clean'] + " " +
    df['comments_text_clean']
)

output_path = 'data/labeled_dataset.csv'
df.to_csv(output_path, index=False)
print(f"Saved at: {output_path}")