import pandas as pd
import numpy as np
import warnings
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, OneHotEncoder, OrdinalEncoder
from sklearn.feature_selection import SelectFromModel
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
import joblib

warnings.filterwarnings('ignore')

def load_and_preprocess_base():
    df = pd.read_csv('data/raw/titanic.csv')
    # 파생변수 생성 (필수)
    df['FamilySize'] = df['SibSp'] + df['Parch'] + 1
    df['FarePerPerson'] = df['Fare'] / df['FamilySize']
    df['IsAlone'] = (df['FamilySize'] == 1).astype(int)
    
    # Title 파생변수
    df['Title'] = df['Name'].str.extract(' ([A-Za-z]+)\.', expand=False)
    df['Title'] = df['Title'].replace(['Lady', 'Countess','Capt', 'Col', 'Don', 'Dr', 'Major', 'Rev', 'Sir', 'Jonkheer', 'Dona'], 'Rare')
    df['Title'] = df['Title'].replace('Mlle', 'Miss')
    df['Title'] = df['Title'].replace('Ms', 'Miss')
    df['Title'] = df['Title'].replace('Mme', 'Mrs')
    
    # 불필요한 컬럼 제거
    df.drop(['PassengerId', 'Name', 'Ticket', 'Cabin'], axis=1, inplace=True)
    
    return df

def get_experiment_pipeline(exp_name, num_features, cat_features):
    """
    각 실험 조건에 맞는 전처리 파이프라인(ColumnTransformer)과 Feature Selection을 반환
    """
    if exp_name == 'Base':
        # Base: 결측치 제거 후 숫자형만 사용 (문자열 등 인코딩 없이)
        # 단, pipeline 동작을 위해 통과시키는 형태로 구현하고 학습 전 데이터에서 NA를 drop
        num_transformer = 'passthrough'
        cat_transformer = 'drop'
        selector = 'passthrough'
        
    elif exp_name == 'Exp-1':
        num_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='mean')),
            ('scaler', StandardScaler())
        ])
        cat_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('encoder', OneHotEncoder(handle_unknown='ignore'))
        ])
        selector = 'passthrough'
        
    elif exp_name == 'Exp-2':
        num_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='median')),
            ('scaler', MinMaxScaler())
        ])
        cat_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('encoder', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1))
        ])
        # 변수 선택: RandomForest 기반 상위 변수 선택
        selector = SelectFromModel(RandomForestClassifier(n_estimators=50, random_state=42), threshold='median')
        
    elif exp_name == 'Exp-3':
        num_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('scaler', RobustScaler())
        ])
        cat_transformer = Pipeline(steps=[
            ('imputer', SimpleImputer(strategy='most_frequent')),
            ('encoder', OneHotEncoder(handle_unknown='ignore'))
        ])
        selector = SelectFromModel(RandomForestClassifier(n_estimators=50, random_state=42), threshold='mean')
        
    else:
        raise ValueError("Unknown experiment")
        
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', num_transformer, num_features),
            ('cat', cat_transformer, cat_features)
        ])
        
    return preprocessor, selector

def evaluate_model(model, X_test, y_test):
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else y_pred
    return {
        'Accuracy': round(accuracy_score(y_test, y_pred), 4),
        'Precision': round(precision_score(y_test, y_pred), 4),
        'Recall': round(recall_score(y_test, y_pred), 4),
        'F1-score': round(f1_score(y_test, y_pred), 4),
        'ROC-AUC': round(roc_auc_score(y_test, y_prob), 4)
    }

def run_experiments():
    df = load_and_preprocess_base()
    
    # 훈련/테스트 분할
    target = 'Survived'
    X = df.drop(target, axis=1)
    y = df[target]
    
    # 숫자형/범주형 변수 분리
    num_features = X.select_dtypes(include=['int64', 'float64']).columns.tolist()
    cat_features = X.select_dtypes(include=['object']).columns.tolist()
    
    models = {
        'LogisticRegression': LogisticRegression(max_iter=500, random_state=42),
        'RandomForest': RandomForestClassifier(random_state=42),
        'XGBoost': XGBClassifier(random_state=42, eval_metric='logloss'),
        'LightGBM': LGBMClassifier(random_state=42, verbose=-1)
    }
    
    experiments = ['Base', 'Exp-1', 'Exp-2', 'Exp-3']
    results = []
    
    best_model_info = {'score': 0, 'model': None, 'exp': '', 'model_name': '', 'X_train': None, 'y_train': None}
    
    for exp in experiments:
        print(f"\\n--- Running {exp} ---")
        
        preprocessor, selector = get_experiment_pipeline(exp, num_features, cat_features)
        
        # Base 실험의 경우 NA drop 후 숫자형만 사용
        if exp == 'Base':
            df_base = df.dropna(subset=num_features + [target])
            X_exp = df_base[num_features]
            y_exp = df_base[target]
            preprocessor = 'passthrough' # 아무 처리 안함
        else:
            X_exp = X
            y_exp = y
            
        X_train, X_test, y_train, y_test = train_test_split(X_exp, y_exp, test_size=0.2, random_state=42, stratify=y_exp)
        
        for name, clf in models.items():
            if exp == 'Base':
                pipeline = Pipeline(steps=[('classifier', clf)])
            else:
                pipeline = Pipeline(steps=[
                    ('preprocessor', preprocessor),
                    ('feature_selection', selector),
                    ('classifier', clf)
                ])
            
            try:
                pipeline.fit(X_train, y_train)
                metrics = evaluate_model(pipeline, X_test, y_test)
                
                # 결과 기록
                res = {'Experiment': exp, 'Model': name}
                res.update(metrics)
                results.append(res)
                print(f"{exp} | {name} => F1: {metrics['F1-score']}, AUC: {metrics['ROC-AUC']}")
                
                # 최고 모델 저장 (SHAP 등 분석용)
                if metrics['ROC-AUC'] > best_model_info['score'] and exp != 'Base':
                    best_model_info['score'] = metrics['ROC-AUC']
                    best_model_info['model'] = pipeline
                    best_model_info['exp'] = exp
                    best_model_info['model_name'] = name
                    best_model_info['X_train'] = X_train
                    best_model_info['y_train'] = y_train
                    
            except Exception as e:
                print(f"Error in {exp} with {name}: {str(e)}")
                
    # GridSearchCV 가산점 항목을 위한 간단한 튜닝 (Best 실험 기준 LightGBM)
    print("\n--- Running GridSearchCV for Best Pipeline ---")
    if best_model_info['model'] is not None:
        try:
            # 베스트 파이프라인 복제 및 파라미터 그리드 적용
            base_pl = best_model_info['model']
            param_grid = {}
            if 'RandomForest' in best_model_info['model_name']:
                param_grid = {'classifier__n_estimators': [50, 100], 'classifier__max_depth': [None, 5, 10]}
            elif 'LightGBM' in best_model_info['model_name']:
                param_grid = {'classifier__n_estimators': [50, 100], 'classifier__learning_rate': [0.01, 0.1]}
            elif 'XGBoost' in best_model_info['model_name']:
                param_grid = {'classifier__n_estimators': [50, 100], 'classifier__max_depth': [3, 5]}
            else:
                param_grid = {'classifier__C': [0.1, 1.0, 10.0]}
                
            grid = GridSearchCV(base_pl, param_grid, cv=3, scoring='roc_auc', n_jobs=-1)
            grid.fit(best_model_info['X_train'], best_model_info['y_train'])
            
            print(f"Best params: {grid.best_params_}")
            joblib.dump(grid.best_estimator_, 'data/best_pipeline.pkl')
            joblib.dump(best_model_info['X_train'], 'data/best_X_train.pkl')
        except Exception as e:
            print(f"GridSearchCV Failed: {e}")
            
    # 결과 저장
    results_df = pd.DataFrame(results)
    results_df.to_csv('data/performance_summary.csv', index=False)
    print("\n=== Experiment Results Summary ===")
    print(results_df)

if __name__ == "__main__":
    run_experiments()
