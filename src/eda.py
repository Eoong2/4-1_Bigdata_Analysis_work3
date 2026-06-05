import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as plt_sns
import seaborn as sns

def perform_eda():
    os.makedirs('plots', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # 1. 데이터 로드
    df = pd.read_csv('data/raw/titanic.csv')
    
    # 2. 결측치 비율 분석
    missing_ratio = df.isnull().sum() / len(df) * 100
    missing_df = pd.DataFrame({'Missing_Count': df.isnull().sum(), 'Missing_Ratio(%)': missing_ratio})
    missing_df = missing_df[missing_df['Missing_Count'] > 0].sort_values(by='Missing_Ratio(%)', ascending=False)
    
    # 3. 이상치 탐색 (IQR 기준, 수치형 대상)
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    outlier_dict = {}
    for col in num_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        outliers = df[(df[col] < Q1 - 1.5 * IQR) | (df[col] > Q3 + 1.5 * IQR)]
        outlier_dict[col] = len(outliers)
    
    # 요약 텍스트 작성
    summary_text = []
    summary_text.append("=== 1. 결측치 분석 ===")
    summary_text.append(missing_df.to_string())
    summary_text.append("\n=== 2. 이상치 탐색 (IQR 기반 개수) ===")
    for col, count in outlier_dict.items():
        summary_text.append(f"{col}: {count}개")
    
    summary_text.append("\n=== 3. 타겟 변수 불균형 여부 ===")
    target_counts = df['Survived'].value_counts()
    target_ratio = df['Survived'].value_counts(normalize=True) * 100
    summary_text.append(f"사망 (0): {target_counts[0]}명 ({target_ratio[0]:.2f}%)")
    summary_text.append(f"생존 (1): {target_counts[1]}명 ({target_ratio[1]:.2f}%)")
    if target_ratio[0] > 60 or target_ratio[1] > 60:
        summary_text.append("-> 타겟 변수에 다소 불균형이 존재함.")
        
    summary_text.append("\n=== 4. 주요 변수 특징 ===")
    summary_text.append("- Age: 결측치가 약 20% 존재하므로 적절한 대치 전략(Imputation) 필요.")
    summary_text.append("- Cabin: 결측치가 77% 이상으로 매우 많아, 활용 시 특별한 처리가 필요하거나 변수 제외 고려.")
    summary_text.append("- Fare: 이상치가 다수 발견되며, 분포가 한쪽으로 치우쳐 있음(Right-skewed). 스케일링/변환 필요.")
    summary_text.append("- Pclass, Sex, Embarked: 생존율에 유의미한 차이를 보일 것으로 예상되는 주요 범주형 변수.")
    
    with open('data/eda_summary.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(summary_text))
    
    # 4. 필수 시각화 저장
    sns.set_theme(style="whitegrid")
    
    # (1) 타겟 변수 분포 (Countplot)
    plt.figure(figsize=(6, 4))
    sns.countplot(data=df, x='Survived', palette='pastel')
    plt.title('Target Variable Distribution (Survived)')
    plt.savefig('plots/01_Target_Distribution.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # (2) Histogram (수치형 분포)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    sns.histplot(df['Age'].dropna(), kde=True, ax=ax[0], color='skyblue')
    ax[0].set_title('Age Distribution')
    sns.histplot(df['Fare'].dropna(), kde=True, ax=ax[1], color='salmon')
    ax[1].set_title('Fare Distribution')
    plt.savefig('plots/02_Histogram_Age_Fare.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # (3) Boxplot (범주에 따른 수치형 분포 및 이상치)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    sns.boxplot(data=df, x='Survived', y='Age', ax=ax[0], palette='Set2')
    ax[0].set_title('Age by Survival')
    sns.boxplot(data=df, x='Pclass', y='Fare', ax=ax[1], palette='Set3')
    ax[1].set_title('Fare by Pclass')
    plt.savefig('plots/03_Boxplot_Age_Fare.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # (4) Countplot/Barplot (범주형 변수 분석)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    sns.countplot(data=df, x='Sex', hue='Survived', ax=ax[0], palette='pastel')
    ax[0].set_title('Survival Count by Sex')
    sns.countplot(data=df, x='Embarked', hue='Survived', ax=ax[1], palette='pastel')
    ax[1].set_title('Survival Count by Embarked')
    plt.savefig('plots/04_Countplot_Cat.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # (5) Heatmap (상관관계 분석)
    plt.figure(figsize=(8, 6))
    corr = df[num_cols].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", vmin=-1, vmax=1)
    plt.title('Correlation Heatmap')
    plt.savefig('plots/05_Correlation_Heatmap.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("EDA completed. Summaries saved to 'data/eda_summary.txt' and plots saved to 'plots/' directory.")

if __name__ == "__main__":
    perform_eda()
