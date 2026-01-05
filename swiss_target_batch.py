import requests
import time
import re
import pandas as pd
from io import StringIO

PREDICT_URL = "https://www.swisstargetprediction.ch/predict.php"
RESULT_URL_TEMPLATE = "https://www.swisstargetprediction.ch/result.php?job={job_id}&organism={organism}"
HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://www.swisstargetprediction.ch",
    "Referer": "https://www.swisstargetprediction.ch/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
}


def submit_smiles(smiles: str, organism: str = "Homo_sapiens") -> str:
    """提交 SMILES，返回 job ID"""

    session = requests.Session()
    session.headers.update(HEADERS)
    resp_home = session.get("https://www.swisstargetprediction.ch", timeout=15)
    resp_home.raise_for_status()

    # 注意：ioi=2 是示例提交，必须保留
    body = f"organism={organism}&smiles={smiles}&Example=&ioi=2"
    resp = requests.post(PREDICT_URL, data=body, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    # 检查是否被拒绝
    if "Your job will not submitted" in resp.text:
        raise ValueError("SMILES rejected by server")

    # 尝试从重定向 URL 或页面中提取 job ID
    job_match = re.search(r"job=(\d+)", resp.url) or re.search(r"job=(\d+)", resp.text)
    if job_match:
        return job_match.group(1)
    else:
        raise RuntimeError("Failed to extract job ID from response.")


def fetch_result(job_id: str, organism: str = "Homo_sapiens", max_retries: int = 6) -> pd.DataFrame:
    """获取结果表格，最多尝试 max_retries 次"""
    result_url = RESULT_URL_TEMPLATE.format(job_id=job_id, organism=organism)

    for attempt in range(max_retries):
        try:
            resp = requests.get(result_url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                text = resp.text
                # 如果还在计算，会显示 loading 或提交成功提示
                if "Calculations can take up to one minute" in text or "Target prediction has been submitted" in text:
                    print(f"  ⏳ Job {job_id} still processing... (attempt {attempt + 1})")
                    time.sleep(5)
                    continue

                # 如果包含结果表格（通过 id 判断）
                if 'id="resultTable"' in text:
                    # pandas 直接读取 HTML 表格
                    dfs = pd.read_html(StringIO(text), attrs={"id": "resultTable"})

                    if dfs:
                        df = dfs[0]
                        # 清理列名
                        expected_cols = [
                            "Target", "Common name", "Uniprot ID", "ChEMBL ID",
                            "Target Class", "Probability*", "Known actives (3D/2D)"
                        ]
                        if len(df.columns) == len(expected_cols):
                            df.columns = expected_cols
                        return df
        except Exception as e:
            print(f"  ⚠️ Attempt {attempt + 1} error: {e}")
        time.sleep(5)

    raise TimeoutError(f"Job {job_id} did not return results after {max_retries} attempts.")


def batch_predict(smiles_list, organism="Homo_sapiens", output_csv="swiss_results.csv"):
    all_results = []
    for i, smiles in enumerate(smiles_list):
        print(f"[{i+1}/{len(smiles_list)}] Submitting: {smiles}")
        try:
            job_id = submit_smiles(smiles, organism)
            print(f"  → Job ID: {job_id}")
            df = fetch_result(job_id, organism)
            df["input_smiles"] = smiles
            all_results.append(df)
            time.sleep(2)  # 礼貌间隔
        except Exception as e:
            print(f"  ❌ Failed: {e}")
            continue

    if all_results:
        full_df = pd.concat(all_results, ignore_index=True)
        full_df.to_csv(output_csv, index=False)
        print(f"\n✅ All results saved to {output_csv}")
    else:
        print("⚠️ No valid results collected.")


# ============ 使用示例 ============
if __name__ == "__main__":
    smiles_list = [
        "CC(=O)OC1=CC=CC=C1C(=O)O",
        "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",
        "C1=CC(=C(C=C1CCN)O)O",
        "C1=CC(=C(C=C1CCN)O)N",
        "CNC(=O)C1=CC=CC=C1",
    ]
    batch_predict(smiles_list)