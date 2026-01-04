# SwissTargetPrediction Batch Client

[English](README.md) | [中文](README_zh.md)

Automate batch queries to [SwissTargetPrediction](https://www.swisstargetprediction.ch/) using SMILES strings.  
This Python script submits molecules, polls for results, and saves predictions to a CSV file.

> **Note**: This tool is **unofficial** and not affiliated with the [Swiss Institute of Bioinformatics (SIB)](https://www.sib.swiss/). Please respect their server usage policies.

---

## ✨ Features

- Submit multiple SMILES strings in batch
- Automatically poll for job completion (up to 30 seconds by default)
- Parse and save target prediction results with:
  - Target name
  - UniProt & ChEMBL IDs
  - Target class
  - Probability score
  - Known active compounds (3D/2D similarity)
- Save all results to a structured CSV file

---

## 🛠️ Requirements

- Python 3.12+
- Required packages:
  ```bash
  pip install requests pandas lxml html5lib
  ```

---

## 🚀 Usage

1. **Clone or download this repository**
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the script**
   ```python
   python swiss_target_batch.py
   ```
   The default SMILES list is included for demo purposes. Replace it with your own:

   ```python
   smiles_list = [
       "CC(=O)OC1=CC=CC=C1C(=O)O",  # Aspirin
       "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",  # Caffeine
       # Add your SMILES here...
   ]
   ```

4. **Results** are saved to `swiss_results.csv` (configurable via `output_csv` parameter).

---

## ⚠️ Important Notes

- **Rate Limiting**: The SwissTargetPrediction server may block or throttle frequent requests. The script includes a 2-second delay between submissions—**do not remove it**.
- **Session Warm-up**: Before running the script, **manually visit [https://www.swisstargetprediction.ch/](https://www.swisstargetprediction.ch/)** in your browser. This helps initialize cookies/session (some users report 403 errors without this step).
- **Job Limits**: The web server may only accept ~50 jobs per session. For large-scale screening, split your SMILES into chunks and add longer delays.
- **Organism Support**: Default is `"Homo_sapiens"`. Supported values include:
  - `"Homo_sapiens"`
  - `"Mus_musculus"`
  - `"Rattus_norvegicus"`

---

## 📄 Example Output (`swiss_results.csv`)

| Target              | Common name     | Uniprot ID | ChEMBL ID   | Target Class       | Probability* | Known actives (3D/2D) | input_smiles               |
|---------------------|------------------|------------|-------------|--------------------|--------------|------------------------|----------------------------|
| Cyclooxygenase-1    | PTGS1           | P23219     | CHEMBL2737  | Enzyme             | 0.92         | 3D: 0.78 / 2D: 0.85   | CC(=O)OC1=CC=CC=C1C(=O)O   |

---

## 📜 License

This code is released under the **ISC License**.  
The data and predictions are owned by SwissTargetPrediction / SIB.

---

## 💡 Acknowledgments

- [SwissTargetPrediction](https://www.swisstargetprediction.ch/) – a free web service for target prediction.
- [Swiss Institute of Bioinformatics (SIB)](https://www.sib.swiss/)

---

> 🙏 **Please cite the original SwissTargetPrediction paper if you use this in research!**  
> Daina, A., Michielin, O., & Zoete, V. (2019). *SwissTargetPrediction: updated data and new features for efficient prediction of protein targets of small molecules.* Nucleic Acids Research, 47(W1), W357–W364. https://doi.org/10.1093/nar/gkz382
