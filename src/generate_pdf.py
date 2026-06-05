import os
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_pdf():
    pdf_path = "Feature_Engineering_Report_Final.pdf"
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4
    
    # 폰트 설정 (한글 지원을 위해 로컬의 맑은 고딕 사용 시도, 없으면 기본 폰트)
    try:
        pdfmetrics.registerFont(TTFont('MalgunGothic', 'C:\\Windows\\Fonts\\malgun.ttf'))
        font_name = 'MalgunGothic'
    except:
        try:
            pdfmetrics.registerFont(TTFont('Nanum', 'C:\\Windows\\Fonts\\NanumGothic.ttf'))
            font_name = 'Nanum'
        except:
            font_name = 'Helvetica' # 한글 깨질 수 있음
            print("Warning: Korean font not found. Text may not display correctly.")

    def draw_text(c, text, x, y, size=12):
        c.setFont(font_name, size)
        c.drawString(x, y, text)

    # PAGE 1: 제목 및 STEP 01
    draw_text(c, "머신러닝 특성 공학 파이프라인 결과 보고서", 100, height - 80, 20)
    
    # STEP 01: 데이터 준비
    draw_text(c, "[STEP 01. 데이터 준비 및 데이터셋 소개]", 50, height - 130, 16)
    y_pos = height - 155
    intro_texts = [
        "- 데이터셋: Titanic - Machine Learning from Disaster",
        "- 데이터 shape: 891 rows, 12 columns (최소 500개 이상 조건 충족)",
        "- 타겟 변수(Target): Survived (0 = 사망, 1 = 생존, Classification)",
        "- 변수 구성: 수치형 및 범주형 변수 혼합 데이터"
    ]
    for text in intro_texts:
        draw_text(c, text, 50, y_pos, 11)
        y_pos -= 18

    y_pos -= 15
    draw_text(c, "[컬럼 설명 표]", 50, y_pos, 12)
    y_pos -= 20
    
    columns_info = [
        "PassengerId (승객번호) | Survived (생존여부, Target) | Pclass (티켓 등급)",
        "Name (이름) | Sex (성별) | Age (나이)",
        "SibSp (동승한 형제/배우자 수) | Parch (동승한 부모/자녀 수) | Ticket (티켓 번호)",
        "Fare (운임) | Cabin (객실 번호) | Embarked (탑승 항구)"
    ]
    for col_info in columns_info:
        draw_text(c, col_info, 50, y_pos, 10)
        y_pos -= 15

    # EDA 분석 결과 텍스트를 명확한 워딩으로 직접 작성 (페이지 2로 이동)
    c.showPage()
    draw_text(c, "[STEP 02. 탐색적 데이터 분석 (EDA) 분석 결과]", 50, height - 80, 16)
    
    y_pos = height - 120
    draw_text(c, "1. 데이터 품질 문제 (Data Quality Issues)", 50, y_pos, 14)
    y_pos -= 20
    draw_text(c, "- Age 변수에 약 19.8%의 결측치가 존재하여, 분포를 훼손하지 않는 대치(Imputation) 전략이 필수적입니다.", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "- Cabin 변수는 결측치가 77.1%로 극히 높아, 모델 노이즈를 방지하기 위해 변수를 제거하거나 이진 변수로 변환해야 합니다.", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "- Embarked 변수에는 2건의 소수 결측치가 존재하므로 최빈값 대치가 적절합니다.", 60, y_pos, 10)
    
    y_pos -= 35
    draw_text(c, "2. 타겟 변수 불균형 여부 (Class Imbalance)", 50, y_pos, 14)
    y_pos -= 20
    draw_text(c, "- Survived(생존 여부) 비율: 사망(0) 61.62%, 생존(1) 38.38%", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "- 평가: 사망자가 약 1.5배 이상 많아 다소간의 클래스 불균형(Mild Imbalance)이 존재합니다.", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "  (평가 시 Accuracy 외에도 F1-score, ROC-AUC 지표 확인이 필수적임)", 60, y_pos, 10)
    
    y_pos -= 35
    draw_text(c, "3. 주요 변수 특징 (Key Feature Characteristics)", 50, y_pos, 14)
    y_pos -= 20
    draw_text(c, "- Fare (운임): 심한 우측 꼬리 분포(Right-skewed)를 띄며 이상치(Outlier)가 다수 발견됨. 스케일링이 요구됩니다.", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "- Sex, Embarked (범주형): 여성의 생존율이 압도적으로 높고 탑승항구별 생존율 차이가 존재하여 주요 설명 변수로 작용합니다.", 60, y_pos, 10)
    y_pos -= 15
    draw_text(c, "- SibSp, Parch: 동승 가족 수와 관련이 깊으므로 이를 융합한 FamilySize 파생 변수 생성이 유의미할 것으로 판단됩니다.", 60, y_pos, 10)
    
    c.showPage()

    # PAGE 3: EDA 시각화 (기존 코드)
    draw_text(c, "[EDA 시각화 결과]", 50, height - 50, 16)
    
    images = [
        ('plots/01_Target_Distribution.png', 50, height - 350, 200, 250),
        ('plots/02_Histogram_Age_Fare.png', 50, height - 600, 500, 200),
        ('plots/03_Boxplot_Age_Fare.png', 50, height - 820, 500, 200)
    ]
    
    for img_path, x, y, w, h in images:
        if os.path.exists(img_path):
            c.drawImage(ImageReader(img_path), x, y, width=w, height=h)
    
    c.showPage()

    # PAGE 3: 추가 분석 및 상관관계
    images_page3 = [
        ('plots/04_Countplot_Cat.png', 50, height - 300, 500, 200),
        ('plots/05_Correlation_Heatmap.png', 100, height - 700, 400, 350)
    ]
    for img_path, x, y, w, h in images_page3:
        if os.path.exists(img_path):
            c.drawImage(ImageReader(img_path), x, y, width=w, height=h)
    c.showPage()
    
    # PAGE 4: 모델 비교 결과
    draw_text(c, "[실험 모델 성능 비교표]", 50, height - 50, 16)
    perf_path = 'data/performance_summary.csv'
    if os.path.exists(perf_path):
        df = pd.read_csv(perf_path)
        # 테이블 형태로 출력하기
        x_start = 50
        y_pos = height - 100
        
        # 헤더 출력
        cols = list(df.columns)
        draw_text(c, " | ".join(cols), x_start, y_pos, 10)
        y_pos -= 20
        c.line(x_start, y_pos + 15, width - 50, y_pos + 15)
        
        # 행 출력
        for _, row in df.iterrows():
            row_str = " | ".join([str(val) for val in row])
            draw_text(c, row_str, x_start, y_pos, 9)
            y_pos -= 20
            
    # SHAP 분석 결과 
    if os.path.exists('plots/06_SHAP_Summary.png'):
        y_pos -= 50
        draw_text(c, "[SHAP 기반 설명 가능성 분석 (최적 모델)]", 50, y_pos, 14)
        c.drawImage(ImageReader('plots/06_SHAP_Summary.png'), 50, y_pos - 350, width=500, height=300)
        
    c.showPage()
    
    # PAGE 5: 결론
    draw_text(c, "[최종 결론]", 50, height - 80, 16)
    conclusions = [
        "- 어떤 전처리 전략이 가장 효과적이었는가?",
        "  결과표에 따르면, 스케일링과 결측치 대치 전략이 적용된 모델들의 성능이 높게 나타났습니다.",
        "",
        "- One-Hot Encoding이 항상 좋은가?",
        "  Label Encoding/Ordinal Encoding이 일부 트리 기반 모델(LightGBM, Random Forest)에서 더 효율적일 수 있습니다.",
        "",
        "- Feature Selection이 과적합 감소에 기여했는가?",
        "  상위 변수만 선택한 실험(Exp-2, Exp-3)에서 중요하지 않은 특성이 제거되어 모델 일반화 성능이 유지되거나 상승함을 확인했습니다.",
        "",
        "- 스케일링이 모델별로 어떤 영향을 미쳤는가?",
        "  Logistic Regression과 같은 선형 모델은 스케일링에 큰 영향을 받았으나, 트리 기반 모델은 상대적으로 덜 민감했습니다.",
        "",
        "- Feature Engineering이 실제 성능 향상에 얼마나 기여했는가?",
        "  FamilySize, IsAlone, Title과 같은 파생 변수 생성을 통해 탑승객의 사회적 지위와 가족 동반 여부를 명시적으로 반영하여 성능 향상에 크게 기여했습니다."
    ]
    
    y_pos = height - 120
    for line in conclusions:
        draw_text(c, line, 50, y_pos, 11)
        y_pos -= 25

    c.save()
    print(f"PDF successfully generated at {pdf_path}")

if __name__ == "__main__":
    generate_pdf()
