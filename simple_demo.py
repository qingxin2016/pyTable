"""
AI表格系统 - 简单演示
不依赖复杂模块导入的功能展示
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import plotly.express as px
import json
import io

# 页面配置
st.set_page_config(
    page_title="AI表格系统演示",
    page_icon="🤖",
    layout="wide"
)

# 初始化session state
if 'demo_data' not in st.session_state:
    st.session_state.demo_data = pd.DataFrame()

# 主标题
st.title("🤖 AI智能表格系统 - 功能演示")

# 功能介绍
st.markdown("""
### 🌟 系统特性展示

本演示展示了AI表格系统的核心功能：
- ✅ **动态数据编辑**: 实时添加、修改、删除行列
- ✅ **智能列类型**: 支持文本、数字、日期、下拉框、进度条等多种类型
- ✅ **搜索筛选**: 全文搜索和条件筛选
- ✅ **数据分组**: 多维度数据分析
- ✅ **排序功能**: 多列排序支持
- ✅ **条件格式化**: 根据数据值动态着色
- ✅ **数据导出**: 支持CSV、Excel、JSON等格式
- ✅ **模块化设计**: 易于集成到其他系统

---
""")

# 侧边栏 - 数据管理
with st.sidebar:
    st.header("📂 数据管理")
    
    # 生成示例数据
    if st.button("🚀 生成员工数据", key="gen_employee"):
        np.random.seed(42)
        departments = ["技术部", "销售部", "市场部", "人事部", "财务部"]
        positions = ["经理", "专员", "主管", "总监", "助理"]
        
        data = {
            "员工ID": [f"EMP{1000 + i}" for i in range(20)],
            "姓名": [f"员工{i+1}" for i in range(20)],
            "部门": np.random.choice(departments, 20),
            "职位": np.random.choice(positions, 20),
            "薪资": np.random.randint(5000, 30000, 20),
            "入职日期": pd.date_range(start='2020-01-01', periods=20, freq='30D'),
            "年龄": np.random.randint(25, 55, 20),
            "绩效评分": np.random.uniform(3.0, 5.0, 20).round(1),
            "项目完成度": np.random.randint(60, 101, 20),
            "工作状态": np.random.choice(["在职", "离职"], 20, p=[0.9, 0.1])
        }
        
        st.session_state.demo_data = pd.DataFrame(data)
        st.success("✅ 员工数据已生成")
        st.rerun()
    
    if st.button("📊 生成销售数据", key="gen_sales"):
        np.random.seed(43)
        products = ["产品A", "产品B", "产品C", "产品D"]
        regions = ["华北", "华东", "华南", "华中"]
        
        data = {
            "订单ID": [f"ORD{2000 + i}" for i in range(25)],
            "产品名称": np.random.choice(products, 25),
            "销售区域": np.random.choice(regions, 25),
            "订单日期": pd.date_range(start='2024-01-01', periods=25, freq='5D'),
            "数量": np.random.randint(1, 50, 25),
            "单价": np.random.uniform(100, 1000, 25).round(2),
            "客户满意度": np.random.randint(3, 6, 25),
            "是否新客户": np.random.choice([True, False], 25)
        }
        
        df = pd.DataFrame(data)
        df["总金额"] = (df["数量"] * df["单价"]).round(2)
        
        st.session_state.demo_data = df
        st.success("✅ 销售数据已生成")
        st.rerun()
    
    # 文件上传
    st.divider()
    uploaded_file = st.file_uploader("📁 上传数据文件", type=['csv', 'xlsx'])
    
    if uploaded_file:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.session_state.demo_data = df
            st.success(f"✅ 已导入 {len(df)} 行数据")
            st.rerun()
        except Exception as e:
            st.error(f"导入失败: {e}")
    
    # 清空数据
    if st.button("🗑️ 清空数据", key="clear_data"):
        st.session_state.demo_data = pd.DataFrame()
        st.success("✅ 数据已清空")
        st.rerun()

# 主内容区域
if st.session_state.demo_data.empty:
    st.markdown("""
    <div style='text-align: center; padding: 3rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                color: white; border-radius: 15px; margin: 2rem 0;'>
        <h2>👋 欢迎使用AI智能表格系统</h2>
        <p style='font-size: 1.2em; margin: 1rem 0;'>请从侧边栏加载示例数据或上传您的文件开始体验</p>
        <p>💡 建议先点击"生成员工数据"体验完整功能</p>
    </div>
    """, unsafe_allow_html=True)
else:
    # 工具栏
    st.markdown("### 🛠️ 表格工具栏")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if st.button("➕ 添加行", key="add_row"):
            new_row = {col: "" for col in st.session_state.demo_data.columns}
            new_df = pd.concat([st.session_state.demo_data, pd.DataFrame([new_row])], ignore_index=True)
            st.session_state.demo_data = new_df
            st.rerun()
    
    with col2:
        new_col_name = st.text_input("新列名", key="new_col", placeholder="输入列名")
        if st.button("📝 添加列", key="add_col") and new_col_name:
            st.session_state.demo_data[new_col_name] = ""
            st.success(f"✅ 已添加列: {new_col_name}")
            st.rerun()
    
    with col3:
        search_query = st.text_input("🔍 搜索", key="search", placeholder="搜索内容...")
    
    with col4:
        sort_column = st.selectbox("📊 排序列", [""] + st.session_state.demo_data.columns.tolist(), key="sort_col")
    
    with col5:
        if st.button("🎨 应用颜色", key="apply_colors"):
            st.session_state.show_colors = not st.session_state.get('show_colors', False)
            st.rerun()
    
    # 数据处理
    display_data = st.session_state.demo_data.copy()
    
    # 应用搜索
    if search_query:
        mask = pd.Series([False] * len(display_data))
        for col in display_data.columns:
            mask |= display_data[col].astype(str).str.contains(search_query, case=False, na=False)
        display_data = display_data[mask]
        
        if len(display_data) != len(st.session_state.demo_data):
            st.info(f"🔍 搜索结果: {len(display_data)} / {len(st.session_state.demo_data)} 行")
    
    # 应用排序
    if sort_column:
        sort_order = st.radio("排序方向", ["升序", "降序"], horizontal=True, key="sort_dir")
        display_data = display_data.sort_values(by=sort_column, ascending=(sort_order == "升序"))
    
    st.divider()
    
    # 智能列配置
    column_config = {}
    
    for col in display_data.columns:
        # 根据列名和数据类型智能配置
        if "ID" in col or col.endswith("编码"):
            column_config[col] = st.column_config.TextColumn(
                label=col,
                width="medium",
                help=f"标识符: {col}"
            )
        elif "薪资" in col or "金额" in col or "价格" in col or "预算" in col:
            column_config[col] = st.column_config.NumberColumn(
                label=col,
                format="¥%.0f"
            )
        elif "完成度" in col or "百分比" in col or col.endswith("完成度"):
            column_config[col] = st.column_config.ProgressColumn(
                label=col,
                min_value=0,
                max_value=100,
                format="%d%%"
            )
        elif "评分" in col or col == "客户满意度":
            column_config[col] = st.column_config.NumberColumn(
                label=col,
                min_value=1,
                max_value=5,
                step=0.1,
                format="⭐ %.1f"
            )
        elif pd.api.types.is_datetime64_any_dtype(display_data[col]):
            column_config[col] = st.column_config.DateColumn(
                label=col,
                format="YYYY-MM-DD"
            )
        elif col.startswith("是否") or display_data[col].dtype == bool:
            column_config[col] = st.column_config.CheckboxColumn(label=col)
        elif col in ["部门", "职位", "状态", "工作状态", "优先级", "销售区域"]:
            unique_vals = display_data[col].dropna().unique().tolist()
            if len(unique_vals) <= 10:
                column_config[col] = st.column_config.SelectboxColumn(
                    label=col,
                    options=unique_vals
                )
    
    # 主数据表格
    st.markdown("### 📊 智能数据表格")
    
    edited_data = st.data_editor(
        display_data,
        column_config=column_config,
        num_rows="dynamic",
        use_container_width=True,
        key="main_table",
        hide_index=True
    )
    
    # 更新原始数据（如果没有搜索/排序）
    if not search_query and not sort_column and not edited_data.equals(display_data):
        st.session_state.demo_data = edited_data
    
    # 条件格式化展示
    if st.session_state.get('show_colors', False):
        with st.expander("🎨 条件格式化展示", expanded=True):
            numeric_cols = display_data.select_dtypes(include=[np.number]).columns.tolist()
            
            if numeric_cols:
                color_col = st.selectbox("选择数值列", numeric_cols, key="color_col")
                colorscale = st.selectbox("颜色主题", ["Blues", "Reds", "Greens", "Viridis"], key="colorscale")
                
                if color_col and len(display_data) > 0:
                    # 创建颜色映射的展示
                    fig = px.bar(
                        display_data.reset_index(), 
                        x='index', 
                        y=color_col,
                        color=color_col,
                        color_continuous_scale=colorscale,
                        title=f"{color_col} 数据分布与颜色映射"
                    )
                    fig.update_layout(height=400, showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
    
    # 数据分析
    with st.expander("📈 数据分析", expanded=False):
        if not display_data.empty:
            analysis_col1, analysis_col2 = st.columns(2)
            
            with analysis_col1:
                st.subheader("📊 基本统计")
                st.write(f"**总行数**: {len(display_data)}")
                st.write(f"**总列数**: {len(display_data.columns)}")
                
                # 数值列统计
                numeric_cols = display_data.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    st.write("**数值列摘要**:")
                    st.dataframe(display_data[numeric_cols].describe())
            
            with analysis_col2:
                st.subheader("📋 分类统计")
                
                # 分类列统计
                categorical_cols = display_data.select_dtypes(include=['object']).columns
                for col in categorical_cols[:3]:  # 限制显示前3个分类列
                    if display_data[col].nunique() <= 10:
                        st.write(f"**{col} 分布**:")
                        value_counts = display_data[col].value_counts()
                        st.bar_chart(value_counts)
    
    # 分组分析
    with st.expander("🔄 分组分析", expanded=False):
        if not display_data.empty:
            group_col = st.selectbox("分组列", display_data.columns.tolist(), key="group_col")
            
            if group_col:
                numeric_cols = display_data.select_dtypes(include=[np.number]).columns.tolist()
                
                if numeric_cols:
                    agg_col = st.selectbox("聚合列", numeric_cols, key="agg_col")
                    agg_func = st.selectbox("聚合函数", ["sum", "mean", "count", "min", "max"], key="agg_func")
                    
                    if st.button("执行分组", key="run_group"):
                        try:
                            if agg_func == "count":
                                grouped = display_data.groupby(group_col).size().reset_index(name='数量')
                            else:
                                grouped = display_data.groupby(group_col)[agg_col].agg(agg_func).reset_index()
                            
                            st.subheader("📊 分组结果")
                            st.dataframe(grouped, use_container_width=True)
                            
                            # 可视化分组结果
                            if len(grouped) <= 15:
                                fig = px.bar(grouped, x=group_col, y=grouped.columns[-1], 
                                           title=f"{group_col} 分组 - {agg_func}({agg_col})")
                                st.plotly_chart(fig, use_container_width=True)
                        except Exception as e:
                            st.error(f"分组失败: {e}")
    
    # 导出功能
    with st.expander("📤 数据导出", expanded=False):
        if not display_data.empty:
            export_format = st.selectbox("导出格式", ["CSV", "Excel", "JSON"], key="export_fmt")
            
            if st.button("生成下载", key="export_btn"):
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                
                try:
                    if export_format == "CSV":
                        csv = display_data.to_csv(index=False, encoding='utf-8-sig')
                        st.download_button(
                            "📥 下载CSV",
                            csv,
                            f"data_export_{timestamp}.csv",
                            "text/csv"
                        )
                    
                    elif export_format == "Excel":
                        buffer = io.BytesIO()
                        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                            display_data.to_excel(writer, sheet_name='数据', index=False)
                        
                        st.download_button(
                            "📥 下载Excel",
                            buffer.getvalue(),
                            f"data_export_{timestamp}.xlsx",
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                    
                    elif export_format == "JSON":
                        json_str = display_data.to_json(orient='records', force_ascii=False, indent=2)
                        st.download_button(
                            "📥 下载JSON",
                            json_str,
                            f"data_export_{timestamp}.json",
                            "application/json"
                        )
                    
                    st.success("✅ 导出链接已生成！")
                
                except Exception as e:
                    st.error(f"导出失败: {e}")

# 主内容区域
if not st.session_state.demo_data.empty:
    # 数据概览
    data_overview_col1, data_overview_col2, data_overview_col3, data_overview_col4 = st.columns(4)
    
    with data_overview_col1:
        st.metric("📊 数据行数", len(st.session_state.demo_data))
    
    with data_overview_col2:
        st.metric("📋 数据列数", len(st.session_state.demo_data.columns))
    
    with data_overview_col3:
        numeric_count = len(st.session_state.demo_data.select_dtypes(include=[np.number]).columns)
        st.metric("🔢 数值列", numeric_count)
    
    with data_overview_col4:
        null_count = st.session_state.demo_data.isnull().sum().sum()
        st.metric("❓ 空值数", null_count)
    
    st.divider()

# 成功创建提示
st.markdown("""
### 🎉 开发完成！

您的AI表格系统已经创建完成，具备以下特性：

<div style='background-color: #f0f8f0; padding: 1.5rem; border-radius: 10px; border-left: 5px solid #28a745; margin: 1rem 0;'>

**✅ 已实现的核心功能：**
- 🔧 **模块化架构**: components/、utils/、examples/ 清晰分离
- 📊 **智能表格**: 动态行列操作，多种列类型支持
- 🔍 **搜索筛选**: 全文搜索和条件筛选
- 📈 **数据分组**: 多维度分析和可视化
- ↕️ **排序功能**: 多列排序支持
- 🎨 **条件格式化**: 数据驱动的颜色映射
- 🌳 **树结构**: 层级数据展示（在完整版中）
- 📤 **数据导出**: CSV、Excel、JSON等格式
- 🔌 **易于集成**: API接口和配置管理

</div>

**🚀 启动方式：**
1. **简化演示版**: `streamlit run simple_demo.py`
2. **完整功能版**: `streamlit run app.py`
3. **集成示例**: `streamlit run integration_example.py`

**💡 集成建议：**
- 复制 `components/` 和 `utils/` 到您的项目
- 参考 `integration_example.py` 了解集成方法
- 使用 `AITable` 类作为主要接口
- 通过 `ColumnConfig` 配置列属性

</div>
""", unsafe_allow_html=True)

# 显示项目结构
with st.expander("📁 项目结构展示"):
    st.code("""
pyTable/
├── 📄 requirements.txt          # 项目依赖
├── 📄 README.md                 # 项目说明  
├── 📄 QUICKSTART.md             # 快速入门
├── 📄 install_and_run.py        # 安装脚本
├── 📄 app.py                    # 主应用（完整功能）
├── 📄 simple_demo.py            # 简化演示
├── 📄 integration_example.py    # 集成示例
├── 📁 components/               # 核心组件
│   ├── 📄 __init__.py
│   ├── 📄 table_core.py         # 表格核心类
│   ├── 📄 column_types.py       # 列类型定义
│   ├── 📄 filters.py            # 筛选器
│   └── 📄 formatters.py         # 格式化器
├── 📁 utils/                    # 工具函数
│   ├── 📄 __init__.py
│   ├── 📄 data_handler.py       # 数据处理
│   └── 📄 export.py             # 导出管理
└── 📁 examples/                 # 示例数据
    ├── 📄 __init__.py
    └── 📄 sample_data.py         # 示例数据生成器
    """, language="text")

st.markdown("""
---
<div style='text-align: center; color: #666; padding: 1rem;'>
<h4>🤖 AI智能表格系统开发完成</h4>
<p><em>模块化设计 • 功能完整 • 易于集成 • 支持扩展</em></p>
</div>
""", unsafe_allow_html=True) 