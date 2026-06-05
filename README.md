# 🚢 Titanic Feature Engineering Pipeline

## 과제 개요
머신러닝 성능 향상을 위한 특성 공학(Feature Engineering) 파이프라인을 설계하고,
전처리 및 변수 선택 전략에 따른 성능 차이를 비교·분석하는 프로젝트입니다.

## 데이터셋
- **Titanic - Machine Learning from Disaster** (Kaggle)
- 891개 샘플, 12개 변수 (수치형 + 범주형 혼합)
- 타겟 변수: Survived (0 = 사망, 1 = 생존)

## 프로젝트 구조
```
├── src/
│   ├── download_data.py      # 데이터 다운로드 및 기본 구조 확인
│   ├── eda.py                # 탐색적 데이터 분석 (EDA) 및 시각화
│   ├── pipeline_engine.py    # ML 파이프라인 구축 및 실험 비교
│   ├── explainability.py     # SHAP 기반 설명 가능성 분석
│   ├── generate_docx.py      # Word 보고서 자동 생성
│   └── generate_pdf.py       # PDF 보고서 자동 생성
├── plots/                    # EDA 시각화 결과 이미지
├── data/                     # 데이터 및 실험 결과
└── 특성공학_파이프라인_보고서.docx
```

## 실행 방법
```bash
# 1. 필수 라이브러리 설치
pip install pandas numpy matplotlib seaborn scikit-learn xgboost lightgbm shap reportlab python-docx

# 2. 순서대로 실행
python src/download_data.py      # 데이터 다운로드
python src/eda.py                # EDA 수행
python src/pipeline_engine.py    # 파이프라인 실험
python src/explainability.py     # SHAP 분석
python src/generate_docx.py      # 보고서 생성
```

## 실험 설계
| 실험 | 결측치 처리 | 인코딩 | 스케일링 | Feature Selection |
|------|-----------|--------|---------|------------------|
| Base | Drop NA | 없음 | 없음 | 없음 |
| Exp-1 | Mean | One-Hot | Standard | X |
| Exp-2 | Median | Label | MinMax | O |
| Exp-3 | Most Frequent | One-Hot | Robust | O |

## 사용 모델
- Logistic Regression
- Random Forest
- XGBoost
- LightGBM

## 가산점 항목
- ✅ Scikit-learn Pipeline 객체 활용
- ✅ GridSearchCV 적용
- ✅ SHAP 기반 설명 가능성 분석
- ✅ Feature Importance 시각화 고도화
