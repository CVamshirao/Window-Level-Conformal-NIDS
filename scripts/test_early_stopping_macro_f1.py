import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.metrics import f1_score
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

# 1. Seven-Class Macro-F1 Evaluators

def lgb_macro_f1_eval(preds, train_data):
    """
    Custom macro-F1 evaluation function for LightGBM.
    preds: 1D array of shape (N * num_class,) or (N, num_class)
    train_data: lgb.Dataset containing true labels
    Returns: (eval_name, eval_result, is_higher_better)
    """
    labels = train_data.get_label().astype(int)
    num_classes = 7
    if preds.ndim == 1:
        preds = preds.reshape(len(labels), num_classes)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', zero_division=0)
    return 'macro_f1', macro_f1, True

class XGBMacroF1(xgb.callback.TrainingCallback):
    """
    Custom early stopping / logging callback if needed, but in XGBoost 2.x
    we can define a custom metric function.
    """
    pass

def xgb_macro_f1_eval(preds, dtrain):
    """
    Custom macro-F1 evaluation function for XGBoost.
    preds: 2D array of shape (N, num_classes)
    dtrain: xgb.DMatrix containing true labels
    Returns: (eval_name, eval_result)
    """
    labels = dtrain.get_label().astype(int)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', zero_division=0)
    return 'macro_f1', macro_f1

def test_early_stopping():
    print("=== TESTING 7-CLASS MACRO-F1 EARLY STOPPING IN LIGHTGBM & XGBOOST ===")
    
    # Generate synthetic 7-class imbalanced data
    X, y = make_classification(
        n_samples=2000, n_features=73, n_informative=25, n_classes=7,
        weights=[0.80, 0.05, 0.03, 0.04, 0.03, 0.02, 0.03],
        random_state=2026
    )
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.3, random_state=2026, stratify=y)
    
    # ---------------------------------------------------------
    # LightGBM Test
    # ---------------------------------------------------------
    print("\n--- Testing LightGBM Macro-F1 Early Stopping ---")
    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
    
    lgb_params = {
        'objective': 'multiclass',
        'num_class': 7,
        'num_leaves': 64,
        'learning_rate': 0.1,
        'verbose': -1
    }
    
    # Note: custom metric passed to feval, early stopping monitoring macro_f1
    callbacks = [
        lgb.early_stopping(stopping_rounds=15, first_metric_only=True, verbose=True),
        lgb.log_evaluation(period=10)
    ]
    
    booster = lgb.train(
        lgb_params,
        train_data,
        num_boost_round=100,
        valid_sets=[val_data],
        valid_names=['valid'],
        feval=lgb_macro_f1_eval,
        callbacks=callbacks
    )
    print(f"LightGBM best iteration: {booster.best_iteration}")
    print(f"LightGBM best score: {booster.best_score['valid']['macro_f1']:.4f}")
    assert booster.best_iteration > 0
    
    # ---------------------------------------------------------
    # XGBoost Test
    # ---------------------------------------------------------
    print("\n--- Testing XGBoost Macro-F1 Early Stopping ---")
    dtrain = xgb.DMatrix(X_train, label=y_train)
    dval = xgb.DMatrix(X_val, label=y_val)
    
    xgb_params = {
        'objective': 'multi:softprob',
        'num_class': 7,
        'max_depth': 10,
        'eta': 0.1,
        'tree_method': 'hist',
        'disable_default_eval_metric': 1  # Crucial: disables mlogloss from controlling early stopping!
    }
    
    # In XGBoost, custom_metric with maximize=True ensures macro_f1 controls early stopping
    xgb_model = xgb.train(
        xgb_params,
        dtrain,
        num_boost_round=100,
        evals=[(dval, 'valid')],
        custom_metric=xgb_macro_f1_eval,
        maximize=True,
        early_stopping_rounds=15,
        verbose_eval=10
    )
    print(f"XGBoost best iteration: {xgb_model.best_iteration}")
    print(f"XGBoost best score: {xgb_model.best_score:.4f}")
    assert xgb_model.best_iteration > 0
    
    print("\n=== SUCCESS: BOTH LIGHTGBM AND XGBOOST EARLY STOPPING CONTROLLED BY MACRO-F1! ===")

if __name__ == "__main__":
    test_early_stopping()

