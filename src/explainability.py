import pandas as pd
import numpy as np
import shap
import joblib
import matplotlib.pyplot as plt
import os

def run_shap_analysis():
    os.makedirs('plots', exist_ok=True)
    
    # 베스트 파이프라인 및 데이터 로드
    try:
        best_pipeline = joblib.load('data/best_pipeline.pkl')
        X_train = joblib.load('data/best_X_train.pkl')
    except Exception as e:
        print(f"Failed to load best model: {e}")
        return
        
    print("Best Model loaded for SHAP analysis.")
    
    # 파이프라인에서 전처리기와 분류기 분리
    preprocessor = best_pipeline.named_steps.get('preprocessor', None)
    selector = best_pipeline.named_steps.get('feature_selection', None)
    classifier = best_pipeline.named_steps['classifier']
    
    # 훈련 데이터 전처리 변환 수행
    if preprocessor != 'passthrough' and preprocessor is not None:
        X_train_transformed = preprocessor.transform(X_train)
    else:
        X_train_transformed = X_train
        
    if selector != 'passthrough' and selector is not None:
        X_train_transformed = selector.transform(X_train_transformed)
        
    # 특성 이름 추출 (가능한 경우)
    feature_names = []
    if preprocessor != 'passthrough' and hasattr(preprocessor, 'get_feature_names_out'):
        try:
            # sklearn 1.0+ 이상에서 지원
            feature_names = preprocessor.get_feature_names_out()
            if selector != 'passthrough' and selector is not None:
                # 선택된 특성 이름
                mask = selector.get_support()
                feature_names = feature_names[mask]
        except:
            feature_names = [f"Feature_{i}" for i in range(X_train_transformed.shape[1])]
    else:
        feature_names = [f"Feature_{i}" for i in range(X_train_transformed.shape[1])]
        
    # X_train을 DataFrame으로 변환
    if isinstance(X_train_transformed, np.ndarray) or type(X_train_transformed).__name__ == 'csr_matrix':
        if type(X_train_transformed).__name__ == 'csr_matrix':
            X_train_transformed = X_train_transformed.toarray()
        X_train_transformed = pd.DataFrame(X_train_transformed, columns=feature_names)
    
    # SHAP 분석 (Tree 기반 및 선형 모델 지원)
    print("Running SHAP Explainer...")
    try:
        classifier_name = type(classifier).__name__
        if classifier_name in ['RandomForestClassifier', 'XGBClassifier', 'LGBMClassifier']:
            explainer = shap.TreeExplainer(classifier)
            shap_values = explainer.shap_values(X_train_transformed)
            
            if isinstance(shap_values, list):
                shap_values_to_plot = shap_values[1] # 생존(1) 클래스
            else:
                shap_values_to_plot = shap_values
        elif classifier_name == 'LogisticRegression':
            # Linear 모델은 shap.Explainer 또는 LinearExplainer 사용
            # StandardScaler 처리된 데이터의 경우 배경 데이터(masker)로 X_train_transformed 사용
            explainer = shap.LinearExplainer(classifier, X_train_transformed)
            shap_values = explainer.shap_values(X_train_transformed)
            shap_values_to_plot = shap_values
        else:
            print(f"SHAP Explainer not supported for {classifier_name}")
            return
            
        plt.figure(figsize=(10, 6))
        shap.summary_plot(shap_values_to_plot, X_train_transformed, show=False)
        plt.savefig('plots/06_SHAP_Summary.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("SHAP analysis completed and saved to plots/06_SHAP_Summary.png")
    except Exception as e:
        print(f"SHAP analysis failed: {e}")

if __name__ == "__main__":
    run_shap_analysis()
