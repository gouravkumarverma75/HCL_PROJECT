# UCI Diabetes 130-US Hospitals Dataset Download Guide

## Dataset Summary
- **Official Name**: Diabetes 130-US hospitals for years 1999-2008 Data Set
- **Host Institution**: Center for Machine Learning and Intelligent Systems, University of California, Irvine (UCI)
- **Primary URL**: https://archive.ics.uci.edu/dataset/296/diabetes+130+us+hospitals+for+years+1999+2008
- **Direct Zip Archive**: https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip
- **Alternate Mirror**: https://archive.ics.uci.edu/ml/machine-learning-databases/00296/dataset_diabetes.zip

---

## Automated Download Commands

### Option A: Using cURL (Linux / macOS / Git Bash)
```bash
# Create directory
mkdir -p data/raw

# Download zip archive
curl -sSL -o data/raw/diabetes.zip "https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip"

# Unpack
unzip -o data/raw/diabetes.zip -d data/raw/
```

### Option B: Using Python
```python
import urllib.request
import zipfile
import os

url = "https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip"
zip_path = "data/raw/diabetes.zip"
extract_dir = "data/raw/"

os.makedirs(extract_dir, exist_ok=True)
print("Downloading UCI Diabetes dataset...")
urllib.request.urlretrieve(url, zip_path)

print("Extracting...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(extract_dir)

print("Dataset ready at data/raw/diabetic_data.csv")
```

---

## Manual Download Instructions
1. Open your browser and navigate to:
   `https://archive.ics.uci.edu/dataset/296/diabetes+130+us+hospitals+for+years+1999+2008`
2. Click the **"Download"** button on the top right.
3. Save `diabetes+130-us+hospitals+for+years+1999-2008.zip` into the project's `data/raw/` directory.
4. Extract the contents. You should have:
   - `diabetic_data.csv` (101,766 records)
   - `IDS_mapping.csv` (ID descriptions)

---

## Dataset Attributes & Verification
Once extracted, verify the file size and checksum:
- Expected uncompressed size of `diabetic_data.csv`: ~19.1 MB
- Expected rows: 101,766 (plus 1 header row)
- Expected columns: 50
- Unique patients: 71,518
