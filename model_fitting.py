import numpy as np
from sklearn.linear_model import LinearRegression

def perform_linear_regression(data, x_col, y_col):
    x = data[x_col].values.reshape(-1, 1)
    y = data[y_col].values
    model = LinearRegression().fit(x, y)
    y_pred = model.predict(x)

    # 计算拟合程度
    r2 = model.score(x, y)
    coef = model.coef_[0]
    intercept = model.intercept_

    # 自动建议内容
    trend = "正相关" if coef > 0 else "负相关" if coef < 0 else "无明显趋势"
    strength = (
        "拟合效果较差，需谨慎使用。" if r2 < 0.3 else
        "拟合效果一般，可作为初步参考。" if r2 < 0.7 else
        "拟合效果良好，具有较强解释能力。"
    )

    analysis = (
        f"数据趋势：{trend}（斜率 = {coef:.4f}）\n"
        f"拟合优度 R² = {r2:.4f}，{strength}\n"
        f"建议：根据图像判断是否存在线性外点或波动异常，如存在，可考虑数据清洗或使用非线性模型。"
    )

    return {
        "model": model,
        "formula": f"y = {coef:.4f}x + {intercept:.4f}",
        "a": coef,
        "b": intercept,
        "y_pred": y_pred,
        "analysis": analysis
    }



def perform_multivariate_regression(data, x_cols, y_col):
    x = data[x_cols].values
    y = data[y_col].values
    model = LinearRegression().fit(x, y)
    y_pred = model.predict(x)
    r2 = model.score(x, y)

    # 构造公式字符串
    formula_parts = [f"{coef:.4f}×{col}" for coef, col in zip(model.coef_, x_cols)]
    formula_str = " + ".join(formula_parts) + f" + {model.intercept_:.4f}"

    # 建议
    positive = [col for col, coef in zip(x_cols, model.coef_) if coef > 0]
    negative = [col for col, coef in zip(x_cols, model.coef_) if coef < 0]
    trend_desc = []
    if positive:
        trend_desc.append(f"正向影响因子：{', '.join(positive)}")
    if negative:
        trend_desc.append(f"负向影响因子：{', '.join(negative)}")
    trend_desc = "; ".join(trend_desc)

    strength = (
        "拟合度较低，建议检查变量选取或数据质量。" if r2 < 0.3 else
        "拟合度中等，可用于初步建模。" if r2 < 0.7 else
        "拟合效果良好，适合建立预测模型。"
    )

    analysis = (
        f"模型涉及自变量数：{len(x_cols)}，{trend_desc}\n"
        f"拟合优度 R² = {r2:.4f}，{strength}\n"
        f"建议：注意是否存在多重共线性或极端异常值，如有可考虑特征选择或正则化回归。"
    )

    return {
        "model": model,
        "formula": f"y = {formula_str}",
        "coefficients": dict(zip(x_cols, model.coef_)),
        "intercept": model.intercept_,
        "y_pred": y_pred,
        "analysis": analysis
    }
