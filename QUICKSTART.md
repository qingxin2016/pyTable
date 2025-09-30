# 🚀 AI表格系统 - 快速入门指南

## 📦 安装步骤

### 方式一：自动安装（推荐）
```bash
python install_and_run.py
```

### 方式二：手动安装
```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动应用
streamlit run app.py
```

## 🎯 快速开始

### 1. 启动应用
运行后访问 http://localhost:8501

### 2. 加载示例数据
- 点击侧边栏的"加载示例数据"
- 选择数据类型（员工管理、销售数据、项目管理等）
- 设置数据行数

### 3. 基本操作
- ➕ **添加行**: 点击"添加行"按钮
- 📝 **添加列**: 点击"添加列"按钮，配置列类型
- ✏️ **编辑数据**: 直接在表格中点击单元格编辑
- 🗑️ **删除**: 在表格中选择行/列进行删除

### 4. 高级功能
- 🔍 **搜索**: 全局搜索或高级筛选
- 📊 **分组**: 多维度数据分组分析
- ↕️ **排序**: 多列排序
- 🎨 **格式化**: 条件格式化和颜色映射
- 🌳 **树结构**: 层级数据展示
- 📤 **导出**: 多格式数据导出

## 🔌 集成到您的项目

### 基本集成
```python
import streamlit as st
import pandas as pd
from components.table_core import AITable
from components.column_types import ColumnType, ColumnConfig

def my_app():
    # 创建表格实例
    table = AITable()
    
    # 加载数据
    data = pd.DataFrame({
        "名称": ["项目A", "项目B"],
        "状态": ["进行中", "已完成"],
        "进度": [80, 100]
    })
    table.load_data(data)
    
    # 配置列类型
    progress_config = ColumnConfig(
        name="进度",
        type=ColumnType.PROGRESS,
        help_text="项目完成百分比"
    )
    table.add_column_config("进度", progress_config)
    
    # 渲染表格
    return table.render()

# 使用
result_data = my_app()
```

### 高级集成
```python
# 带有自定义配置的集成
class CustomTable:
    def __init__(self):
        self.table = AITable()
        self.setup_configurations()
    
    def setup_configurations(self):
        """设置自定义配置"""
        # 预定义列配置
        configs = {
            "状态": ColumnConfig(
                name="状态",
                type=ColumnType.SELECT,
                options=["待处理", "进行中", "已完成"],
                required=True
            ),
            "优先级": ColumnConfig(
                name="优先级",
                type=ColumnType.RATING,
                min_value=1,
                max_value=5
            )
        }
        
        for name, config in configs.items():
            self.table.add_column_config(name, config)
    
    def render_with_business_logic(self):
        """渲染并应用业务逻辑"""
        result = self.table.render()
        
        # 应用业务规则
        if not result.empty:
            # 例：自动计算截止日期
            if "开始日期" in result.columns and "工期" in result.columns:
                result["截止日期"] = pd.to_datetime(result["开始日期"]) + pd.to_timedelta(result["工期"], unit='D')
        
        return result
```

## 📚 API参考

### AITable 主要方法

| 方法 | 说明 | 参数 |
|------|------|------|
| `load_data(df)` | 加载数据 | df: pandas.DataFrame |
| `add_column_config(name, config)` | 添加列配置 | name: str, config: ColumnConfig |
| `render()` | 渲染表格UI | 返回处理后的DataFrame |
| `get_table_state()` | 获取表格状态 | 返回配置字典 |
| `load_table_state(state)` | 加载表格状态 | state: dict |

### ColumnConfig 配置选项

| 属性 | 类型 | 说明 |
|------|------|------|
| `name` | str | 列名 |
| `type` | ColumnType | 列类型 |
| `width` | int | 列宽（像素） |
| `options` | List[str] | 下拉选项 |
| `min_value` | float | 最小值 |
| `max_value` | float | 最大值 |
| `required` | bool | 是否必填 |
| `help_text` | str | 帮助文本 |

### 支持的列类型

- `TEXT` - 文本
- `NUMBER` - 数字
- `INTEGER` - 整数
- `SELECT` - 下拉选择
- `MULTISELECT` - 多选
- `DATE` - 日期
- `DATETIME` - 日期时间
- `BOOLEAN` - 布尔值
- `PROGRESS` - 进度条
- `RATING` - 评分
- `COLOR` - 颜色选择
- `URL` - 链接
- `EMAIL` - 邮箱

## 🎨 主题和样式

系统支持自定义CSS样式，可以通过修改各组件中的样式定义来改变外观。

## 🐛 常见问题

### Q: 如何解决导入错误？
A: 确保运行目录正确，并且所有依赖包已安装

### Q: 数据编辑后丢失怎么办？
A: 使用导出功能定期备份数据，或使用配置管理功能保存表格状态

### Q: 如何自定义列类型？
A: 修改 `components/column_types.py` 文件，添加新的列类型和对应的UI组件

### Q: 能否处理大数据集？
A: 建议单表数据量控制在10万行以内，大数据集建议分批处理或使用分页

## 📞 技术支持

如有问题，请查看：
1. 示例文件中的使用方法
2. 组件源码中的文档字符串
3. Streamlit官方文档

---

**祝您使用愉快！** 🎉 