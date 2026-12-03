# 🌿 校园记账本

一个用于 Python 实验展示的 Streamlit 小项目。通过校园日常收支记录，演示 Python 的数据读取、校验、筛选、统计与可视化。

## 运行方法

建议使用 Python 3.10～3.13。在项目目录打开终端：

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

打开终端提示的本地地址，默认是 http://localhost:8501 。Windows 也可以双击 `start.bat` 启动（首次运行前需要先安装依赖）。

## 功能

- 统计总收入、总支出、期间结余和日均支出。
- 按日期、收支类型和分类筛选账单。
- 用面积图展示每日支出，用环形图展示分类占比。
- 设置月度预算，查看使用进度和超支提示。
- 添加收支记录，查看明细，导入和导出 CSV。
- 内置 29 笔虚构示例数据，开箱即可展示。

数据保存在当前浏览器会话中，刷新、断开或关闭后可能丢失；需要保留时请导出 CSV。CSV 导入会替换当前账本，不修改磁盘中的示例文件。月度预算按所选结束日期所在的整月统计，其他指标随筛选条件更新。

## 文件说明

```text
app.py                  Streamlit 页面、数据校验和统计逻辑
data/demo.csv           虚构的校园收支数据 / CSV 格式模板
requirements.txt        Python 依赖
.streamlit/config.toml  页面主题
start.bat               Windows 启动脚本
screenshots/            本地实际运行截图
```

## CSV 格式

文件采用 UTF-8 编码，包含以下五列。金额为正数，最多两位小数，类型只能为“收入”或“支出”。可直接下载页面中的 CSV 模板。

```csv
日期,类型,分类,金额,备注
2026-12-01,收入,生活费,2000.00,本月生活费
2026-12-01,支出,餐饮,28.50,食堂三餐
```

## 实验知识点

1. 使用 Pandas 读取 CSV，转换日期、校验金额，处理缺失备注。
2. 使用布尔索引筛选记录，使用 `groupby` 和 `sum` 汇总数据。
3. 使用 Plotly 绘制交互式图表。
4. 使用 Streamlit 控件接收输入，通过 `session_state` 保存会话数据。

## 提交方式

本地提交：提交本目录源码及 `screenshots` 中的运行截图。

GitHub 提交（可选）：在自己的 GitHub 账号中新建仓库，将本目录源码和截图上传，提交仓库链接即可。需要在线演示时，可在 Streamlit Community Cloud 选择该仓库，以 `app.py` 为入口部署。

## 运行截图

![收支概览](screenshots/01-overview.png)

![账单明细](screenshots/02-records.png)

![新增账单](screenshots/03-add-record.png)
