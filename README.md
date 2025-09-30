# AI表格系统 (PyTable)

一个功能丰富的AI表格系统，基于Python和Streamlit构建，支持动态数据操作、可视化和智能分析。

## 功能特性

- ✅ 动态新建行和列
- ✅ 智能搜索和筛选
- ✅ 数据分组展示
- ✅ 多列排序
- ✅ 拖拽行列重排
- ✅ 树结构数据展示
- ✅ 条件格式化（动态填色）
- ✅ 多种列类型支持（文本、下拉框、日期、数字等）
- ✅ 模块化设计，易于集成

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

```bash
streamlit run main.py
```

## 项目结构

```
pyTable/
├── main.py                 # 主应用入口
├── components/             # 表格组件
│   ├── __init__.py
│   ├── table_core.py      # 核心表格类
│   ├── column_types.py    # 列类型定义
│   ├── filters.py         # 筛选器
│   └── formatters.py      # 格式化器
├── utils/                 # 工具函数
│   ├── __init__.py
│   ├── data_handler.py    # 数据处理
│   └── export.py          # 导出功能
└── examples/              # 示例数据
    └── sample_data.py
```

## 使用示例

```python
from components.table_core import AITable

# 创建表格实例
table = AITable()

# 在Streamlit中使用
table.render()
``` 