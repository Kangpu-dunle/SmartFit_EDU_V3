import matplotlib.pyplot as plt
import matplotlib
from matplotlib import rcParams
rcParams['font.sans-serif'] = ['SimHei']  # 设置支持中文的字体，如“黑体”
rcParams['axes.unicode_minus'] = False    # 正常显示负号

def generate_plot(data, x_col, y_col, model):
    plt.figure()
    plt.scatter(data[x_col], data[y_col], label='原始数据')
    x_values = data[x_col].values.reshape(-1, 1)
    y_pred = model.predict(x_values)
    plt.plot(data[x_col], y_pred, color='red', label='拟合曲线')
    plt.legend()
    plt.title("数据拟合展示")
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.grid(True)
    plt.savefig("regression_plot.png")
    plt.close()
    return "regression_plot.png"