import pandas as pd
import re

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
excel_path = os.path.join(DATA_DIR, 'Danh_Muc_NVL_Chuan_ERP_GGG.xlsx')
df = pd.read_excel(excel_path)

def clean_text(text):
    if not isinstance(text, str):
        return text
    # Clean Gogi / GGG / GG
    text = re.sub(r'\bGoGi House\b', 'Nhà Hàng K-BBQ', text, flags=re.IGNORECASE)
    text = re.sub(r'\bGoGi\b', 'K-BBQ', text, flags=re.IGNORECASE)
    text = re.sub(r'\bGGG-?\b', 'Cao Cấp', text, flags=re.IGNORECASE)
    text = re.sub(r'\bGolden Gate(?:\s+Group)?\b', 'Hệ Thống Nhà Hàng', text, flags=re.IGNORECASE)
    text = re.sub(r'\bGG\b', 'Chuẩn', text)
    return text.strip()

df['name'] = df['name'].apply(clean_text)
df['note'] = df['note'].apply(clean_text)
if 'substitute' in df.columns:
    df['substitute'] = df['substitute'].apply(clean_text)

clean_excel_path = os.path.join(DATA_DIR, 'Danh_Muc_NVL_Chuan_ERP.xlsx')
df.to_excel(clean_excel_path, index=False)
print(f"Saved clean catalog to {clean_excel_path}")
