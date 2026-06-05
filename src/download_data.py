import os
import pandas as pd

def download_titanic_data():
    # 저장할 디렉토리 생성
    os.makedirs('data/raw', exist_ok=True)
    
    # 데이터가 이미 존재하는지 확인
    file_path = 'data/raw/titanic.csv'
    if os.path.exists(file_path):
        print(f"Data already exists at {file_path}")
        df = pd.read_csv(file_path)
    else:
        # 타이타닉 데이터셋 다운로드 (Public URL)
        url = 'https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv'
        print(f"Downloading data from {url}...")
        df = pd.read_csv(url)
        df.to_csv(file_path, index=False)
        print(f"Data successfully downloaded and saved to {file_path}")
    
    # 데이터 구조 확인
    print("\n--- 데이터 기본 구조 ---")
    print(f"Shape: {df.shape}")
    print("\n--- 컬럼 설명 표 (타입) ---")
    print(df.dtypes)
    print("\n--- 상위 5개 데이터 ---")
    print(df.head())
    
if __name__ == "__main__":
    download_titanic_data()
