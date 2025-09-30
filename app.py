"""
AI表格系统 - 简化版主应用
避免复杂导入的独立应用版本
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import json
import io
from typing import Dict, List, Any, Optional, Tuple
import plotly.express as px

# 页面配置
st.set_page_config(
    page_title="AI智能表格系统",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
.main > div {
    padding-top: 1rem;
}

.stButton > button {
    width: 100%;
    border-radius: 8px;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background-color: #f8f9fa;
    border-color: #007bff;
}

.metric-card {
    background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
    padding: 1.5rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin: 0.5rem 0;
}

.feature-box {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #28a745;
    margin: 1rem 0;
}

.success-box {
    background-color: #d4edda;
    color: #155724;
    padding: 0.75rem;
    border-radius: 8px;
    border-left: 4px solid #28a745;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """初始化session state"""
    if 'table_data' not in st.session_state:
        st.session_state.table_data = pd.DataFrame()
    
    if 'filtered_data' not in st.session_state:
        st.session_state.filtered_data = pd.DataFrame()
    
    if 'column_types' not in st.session_state:
        st.session_state.column_types = {}
    
    if 'search_query' not in st.session_state:
        st.session_state.search_query = ""


def generate_sample_data(data_type: str, num_rows: int = 30) -> pd.DataFrame:
    """生成示例数据"""
    np.random.seed(42)
    
    if data_type == "员工管理":
        departments = ["技术部", "销售部", "市场部", "人事部", "财务部", "运营部"]
        positions = ["实习生", "专员", "主管", "经理", "总监"]
        cities = ["北京", "上海", "广州", "深圳", "杭州", "成都"]
        
        data = {
            "员工ID": [f"EMP{1000 + i}" for i in range(num_rows)],
            "姓名": [f"员工{i+1}" for i in range(num_rows)],
            "部门": np.random.choice(departments, num_rows),
            "职位": np.random.choice(positions, num_rows),
            "工作城市": np.random.choice(cities, num_rows),
            "入职日期": pd.date_range(start='2020-01-01', end='2024-01-01', periods=num_rows),
            "薪资": np.random.randint(5000, 50000, num_rows),
            "年龄": np.random.randint(22, 60, num_rows),
            "工作状态": np.random.choice(["在职", "离职", "休假"], num_rows, p=[0.8, 0.15, 0.05]),
            "绩效评分": np.random.uniform(1, 5, num_rows).round(1),
            "项目完成度": np.random.randint(0, 101, num_rows),
            "邮箱": [f"user{i+1}@company.com" for i in range(num_rows)],
            "是否管理岗": np.random.choice([True, False], num_rows, p=[0.2, 0.8])
        }
    
    elif data_type == "销售数据":
        products = ["产品A", "产品B", "产品C", "产品D", "产品E"]
        regions = ["华北", "华东", "华南", "华中", "西北", "西南"]
        channels = ["线上", "线下", "代理商", "直销"]
        
        data = {
            "订单ID": [f"ORD{10000 + i}" for i in range(num_rows)],
            "产品名称": np.random.choice(products, num_rows),
            "销售区域": np.random.choice(regions, num_rows),
            "销售渠道": np.random.choice(channels, num_rows),
            "订单日期": pd.date_range(start='2024-01-01', end='2024-12-31', periods=num_rows),
            "数量": np.random.randint(1, 100, num_rows),
            "单价": np.random.uniform(10, 1000, num_rows).round(2),
            "客户ID": [f"CUST{5000 + np.random.randint(1, 200)}" for _ in range(num_rows)],
            "销售员": [f"销售员{np.random.randint(1, 20)}" for _ in range(num_rows)],
            "客户满意度": np.random.randint(1, 6, num_rows),
            "是否新客户": np.random.choice([True, False], num_rows, p=[0.3, 0.7])
        }
        
        df = pd.DataFrame(data)
        df["总金额"] = (df["数量"] * df["单价"]).round(2)
        return df
    
    elif data_type == "项目管理":
        project_types = ["Web开发", "移动应用", "数据分析", "AI/ML", "基础设施"]
        priorities = ["高", "中", "低"]
        statuses = ["计划中", "进行中", "测试中", "已完成", "暂停"]
        
        # 创建树结构项目数据
        projects = []
        for i in range(num_rows):
            if i < num_rows // 3:  # 主项目
                parent_id = ""
                project_name = f"主项目-{i+1}"
                level = 0
            else:  # 子项目
                parent_id = f"PROJ{1000 + (i % (num_rows // 3))}"
                project_name = f"子项目-{i+1}"
                level = 1
            
            projects.append({
                "项目ID": f"PROJ{1000 + i}",
                "父项目ID": parent_id,
                "项目名称": project_name,
                "项目类型": np.random.choice(project_types),
                "优先级": np.random.choice(priorities),
                "状态": np.random.choice(statuses),
                "层级": level,
                "开始日期": datetime.now() - timedelta(days=np.random.randint(1, 365)),
                "结束日期": datetime.now() + timedelta(days=np.random.randint(1, 200)),
                "预算": np.random.randint(10000, 1000000),
                "完成百分比": np.random.randint(0, 101),
                "负责人": f"负责人{np.random.randint(1, 10)}",
                "团队规模": np.random.randint(2, 15),
                "风险等级": np.random.choice(["低", "中", "高"], p=[0.5, 0.3, 0.2])
            })
        
        return pd.DataFrame(projects)
    
    else:
        # 基础示例数据
        data = {
            "ID": range(1, num_rows + 1),
            "名称": [f"项目{i}" for i in range(1, num_rows + 1)],
            "数值": np.random.randint(1, 100, num_rows),
            "日期": pd.date_range(start='2024-01-01', periods=num_rows, freq='D'),
            "类别": np.random.choice(["A类", "B类", "C类"], num_rows),
            "状态": np.random.choice(["活跃", "非活跃", "待定"], num_rows),
            "完成度": np.random.randint(0, 101, num_rows)
        }
    
    return pd.DataFrame(data)


def render_data_editor_with_config(df: pd.DataFrame) -> pd.DataFrame:
    """渲染配置化的数据编辑器"""
    if df.empty:
        return df
    
    # 智能列配置
    column_config = {}
    
    for col in df.columns:
        if col in ["员工ID", "订单ID", "项目ID", "客户ID"] or "ID" in col:
            column_config[col] = st.column_config.TextColumn(
                label=col,
                width="medium",
                help=f"唯一标识符: {col}"
            )
        
        elif pd.api.types.is_numeric_dtype(df[col]) and col not in ["年龄", "团队规模"]:
            if "薪资" in col or "金额" in col or "预算" in col or "价格" in col:
                column_config[col] = st.column_config.NumberColumn(
                    label=col,
                    format="¥%.0f",
                    help=f"货币值: {col}"
                )
            elif "百分比" in col or "完成度" in col or col == "项目完成度":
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
                    help=f"评分: {col}"
                )
            else:
                column_config[col] = st.column_config.NumberColumn(label=col)
        
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            column_config[col] = st.column_config.DateColumn(
                label=col,
                format="YYYY-MM-DD"
            )
        
        elif col in ["是否新客户", "是否管理岗"] or col.startswith("是否"):
            column_config[col] = st.column_config.CheckboxColumn(label=col)
        
        elif col in ["邮箱", "email"] or "邮箱" in col:
            column_config[col] = st.column_config.TextColumn(
                label=col,
                help="邮箱地址"
            )
        
        elif col in ["状态", "工作状态", "优先级", "风险等级"] or "状态" in col:
            # 获取该列的唯一值作为选项
            unique_values = df[col].dropna().unique().tolist()
            if unique_values:
                column_config[col] = st.column_config.SelectboxColumn(
                    label=col,
                    options=unique_values
                )
    
    # 渲染数据编辑器
    edited_df = st.data_editor(
        df,
        column_config=column_config,
        num_rows="dynamic",
        use_container_width=True,
        key="smart_data_editor",
        hide_index=True
    )
    
    return edited_df


def render_advanced_search(df: pd.DataFrame) -> pd.DataFrame:
    """渲染高级搜索功能"""
    if df.empty:
        return df
    
    st.subheader("🔍 智能搜索与筛选")
    
    # 快速搜索
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input(
            "全局搜索",
            value=st.session_state.search_query,
            placeholder="在所有列中搜索...",
            key="global_search"
        )
    
    with col2:
        search_columns = st.multiselect(
            "搜索范围",
            options=df.columns.tolist(),
            default=df.columns.tolist(),
            key="search_scope"
        )
    
    filtered_df = df.copy()
    
    # 应用搜索
    if search_query:
        mask = pd.Series([False] * len(df))
        for col in search_columns:
            if col in df.columns:
                mask |= df[col].astype(str).str.contains(search_query, case=False, na=False)
        filtered_df = df[mask]
        
        if len(filtered_df) != len(df):
            st.info(f"🎯 搜索到 {len(filtered_df)} / {len(df)} 条记录")
    
    # 高级筛选器
    with st.expander("🎛️ 高级筛选器", expanded=False):
        filter_cols = st.columns(3)
        
        # 第一个筛选条件
        with filter_cols[0]:
            filter_col1 = st.selectbox("筛选列1", [""] + df.columns.tolist(), key="filter_col1")
            if filter_col1:
                if pd.api.types.is_numeric_dtype(df[filter_col1]):
                    filter_op1 = st.selectbox("操作", ["大于", "小于", "等于", "介于"], key="filter_op1")
                    if filter_op1 == "介于":
                        min_val = st.number_input("最小值", key="filter_min1")
                        max_val = st.number_input("最大值", key="filter_max1")
                        if min_val <= max_val:
                            filtered_df = filtered_df[(filtered_df[filter_col1] >= min_val) & (filtered_df[filter_col1] <= max_val)]
                    else:
                        filter_val1 = st.number_input("值", key="filter_val1")
                        if filter_op1 == "大于":
                            filtered_df = filtered_df[filtered_df[filter_col1] > filter_val1]
                        elif filter_op1 == "小于":
                            filtered_df = filtered_df[filtered_df[filter_col1] < filter_val1]
                        elif filter_op1 == "等于":
                            filtered_df = filtered_df[filtered_df[filter_col1] == filter_val1]
                else:
                    filter_values1 = st.multiselect("选择值", df[filter_col1].unique(), key="filter_vals1")
                    if filter_values1:
                        filtered_df = filtered_df[filtered_df[filter_col1].isin(filter_values1)]
        
        # 第二个筛选条件
        with filter_cols[1]:
            filter_col2 = st.selectbox("筛选列2", [""] + df.columns.tolist(), key="filter_col2")
            if filter_col2:
                if pd.api.types.is_numeric_dtype(df[filter_col2]):
                    filter_op2 = st.selectbox("操作", ["大于", "小于", "等于"], key="filter_op2")
                    filter_val2 = st.number_input("值", key="filter_val2")
                    if filter_op2 == "大于":
                        filtered_df = filtered_df[filtered_df[filter_col2] > filter_val2]
                    elif filter_op2 == "小于":
                        filtered_df = filtered_df[filtered_df[filter_col2] < filter_val2]
                    elif filter_op2 == "等于":
                        filtered_df = filtered_df[filtered_df[filter_col2] == filter_val2]
                else:
                    filter_values2 = st.multiselect("选择值", df[filter_col2].unique(), key="filter_vals2")
                    if filter_values2:
                        filtered_df = filtered_df[filtered_df[filter_col2].isin(filter_values2)]
        
        # 日期范围筛选
        with filter_cols[2]:
            date_columns = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
            if date_columns:
                date_col = st.selectbox("日期列", [""] + date_columns, key="date_filter_col")
                if date_col:
                    date_range = st.date_input("日期范围", value=[], key="date_range")
                    if len(date_range) == 2:
                        start_date, end_date = date_range
                        filtered_df = filtered_df[
                            (filtered_df[date_col].dt.date >= start_date) &
                            (filtered_df[date_col].dt.date <= end_date)
                        ]
    
    return filtered_df


def render_grouping_analysis(df: pd.DataFrame):
    """渲染分组分析"""
    if df.empty:
        return
    
    with st.expander("📊 分组分析", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            group_by = st.multiselect(
                "按以下列分组",
                options=df.columns.tolist(),
                key="group_by_cols"
            )
        
        with col2:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                agg_col = st.selectbox("聚合列", numeric_cols, key="agg_col")
                agg_func = st.selectbox("聚合函数", ["sum", "mean", "count", "min", "max"], key="agg_func")
        
        if group_by and st.button("🔍 执行分组分析", key="run_grouping"):
            try:
                if agg_func == "count":
                    grouped = df.groupby(group_by).size().reset_index(name='数量')
                elif numeric_cols and agg_col:
                    grouped = df.groupby(group_by)[agg_col].agg(agg_func).reset_index()
                    grouped.columns = list(group_by) + [f"{agg_col}_{agg_func}"]
                else:
                    grouped = df.groupby(group_by).size().reset_index(name='计数')
                
                st.subheader("📈 分组结果")
                st.dataframe(grouped, use_container_width=True)
                
                # 可视化
                if len(grouped) <= 20:  # 避免图表过于复杂
                    if len(group_by) == 1:
                        st.bar_chart(grouped.set_index(group_by[0]))
                        
            except Exception as e:
                st.error(f"分组分析失败: {str(e)}")


def render_conditional_formatting_panel(df: pd.DataFrame):
    """渲染条件格式化面板"""
    if df.empty:
        return
    
    st.subheader("🎨 数据可视化与格式化")
    
    # 数值列热力图
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_columns:
        col1, col2 = st.columns(2)
        
        with col1:
            color_column = st.selectbox(
                "选择数值列进行颜色映射",
                options=numeric_columns,
                key="heatmap_column"
            )
        
        with col2:
            colorscale = st.selectbox(
                "颜色主题",
                options=["Blues", "Reds", "Greens", "Viridis", "Plasma", "RdYlBu", "Spectral"],
                key="color_theme"
            )
        
        if st.button("🎨 生成热力图", key="generate_heatmap"):
            # 创建热力图
            fig = px.imshow(
                df[numeric_columns].corr(),
                color_continuous_scale=colorscale,
                title="数值列相关性热力图"
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        
        # 数据分布图
        if st.button("📊 生成分布图", key="generate_distribution"):
            fig = px.histogram(
                df,
                x=color_column,
                color_discrete_sequence=[px.colors.qualitative.Set3[0]],
                title=f"{color_column} 数据分布"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # 状态可视化
    categorical_columns = df.select_dtypes(include=['object']).columns.tolist()
    categorical_columns = [col for col in categorical_columns if df[col].nunique() <= 10]  # 限制分类数量
    
    if categorical_columns:
        with st.expander("📊 分类数据可视化"):
            cat_col = st.selectbox("选择分类列", categorical_columns, key="cat_viz_col")
            
            if cat_col:
                value_counts = df[cat_col].value_counts()
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader(f"📊 {cat_col} 分布")
                    st.bar_chart(value_counts)
                
                with col2:
                    st.subheader(f"🥧 {cat_col} 占比")
                    fig = px.pie(
                        values=value_counts.values,
                        names=value_counts.index,
                        title=f"{cat_col} 分布"
                    )
                    st.plotly_chart(fig, use_container_width=True)


def render_export_panel(df: pd.DataFrame):
    """渲染导出面板"""
    if df.empty:
        return
    
    with st.expander("📤 数据导出", expanded=False):
        st.subheader("💾 导出当前数据")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            export_format = st.selectbox(
                "导出格式",
                options=["CSV", "Excel", "JSON"],
                key="export_format_select"
            )
        
        with col2:
            filename = st.text_input(
                "文件名",
                value=f"export_{datetime.now().strftime('%Y%m%d')}",
                key="export_filename_input"
            )
        
        with col3:
            st.write("数据预览")
            st.write(f"📊 {len(df)} 行 × {len(df.columns)} 列")
        
        if st.button("🚀 生成下载链接", key="generate_download"):
            try:
                timestamp = datetime.now().strftime('%H%M%S')
                
                if export_format == "CSV":
                    csv_data = df.to_csv(index=False, encoding='utf-8-sig')
                    st.download_button(
                        label="📥 下载 CSV 文件",
                        data=csv_data,
                        file_name=f"{filename}_{timestamp}.csv",
                        mime="text/csv",
                        key="download_csv"
                    )
                
                elif export_format == "Excel":
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                        df.to_excel(writer, sheet_name='数据', index=False)
                        
                        # 美化Excel
                        workbook = writer.book
                        worksheet = writer.sheets['数据']
                        
                        # 设置表头格式
                        header_format = workbook.add_format({
                            'bold': True,
                            'text_wrap': True,
                            'valign': 'top',
                            'fg_color': '#4CAF50',
                            'font_color': 'white',
                            'border': 1
                        })
                        
                        for col_num, value in enumerate(df.columns.values):
                            worksheet.write(0, col_num, value, header_format)
                            # 自适应列宽
                            worksheet.set_column(col_num, col_num, max(len(str(value)), 12))
                    
                    st.download_button(
                        label="📥 下载 Excel 文件",
                        data=buffer.getvalue(),
                        file_name=f"{filename}_{timestamp}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key="download_excel"
                    )
                
                elif export_format == "JSON":
                    json_data = df.to_json(orient='records', force_ascii=False, indent=2, date_format='iso')
                    st.download_button(
                        label="📥 下载 JSON 文件",
                        data=json_data,
                        file_name=f"{filename}_{timestamp}.json",
                        mime="application/json",
                        key="download_json"
                    )
                
                st.success("✅ 下载链接已生成！")
                
            except Exception as e:
                st.error(f"❌ 导出失败: {str(e)}")


def render_data_insights(df: pd.DataFrame):
    """渲染数据洞察"""
    if df.empty:
        return
    
    with st.expander("🧠 数据洞察", expanded=False):
        st.subheader("📈 智能数据分析")
        
        # 基本统计
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h4>📊 数据行数</h4>
                <h2>{len(df)}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h4>📋 数据列数</h4>
                <h2>{len(df.columns)}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            null_percentage = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
            st.markdown(f"""
            <div class="metric-card">
                <h4>❓ 缺失率</h4>
                <h2>{null_percentage:.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            memory_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
            st.markdown(f"""
            <div class="metric-card">
                <h4>💾 内存使用</h4>
                <h2>{memory_mb:.2f}MB</h2>
            </div>
            """, unsafe_allow_html=True)
        
        # 数据质量检查
        st.subheader("🔍 数据质量检查")
        
        quality_issues = []
        
        # 检查重复行
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            quality_issues.append(f"⚠️ 发现 {duplicate_count} 行重复数据")
        
        # 检查空值列
        null_cols = df.isnull().sum()
        high_null_cols = null_cols[null_cols > len(df) * 0.5].index.tolist()
        if high_null_cols:
            quality_issues.append(f"⚠️ 高缺失率列: {', '.join(high_null_cols)}")
        
        # 检查数据类型一致性
        for col in df.columns:
            if df[col].dtype == 'object':
                # 检查是否应该是数值类型
                try:
                    pd.to_numeric(df[col].dropna())
                    quality_issues.append(f"💡 建议: '{col}' 可能应该是数值类型")
                except:
                    pass
        
        if quality_issues:
            for issue in quality_issues:
                st.warning(issue)
        else:
            st.success("✅ 数据质量良好，未发现明显问题")


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.title("⚙️ 控制面板")
        
        # 数据加载区域
        st.header("📂 数据加载")
        
        # 示例数据
        sample_type = st.selectbox(
            "示例数据类型",
            options=["员工管理", "销售数据", "项目管理"],
            key="sample_type_select"
        )
        
        sample_rows = st.slider(
            "数据行数",
            min_value=10,
            max_value=100,
            value=30,
            step=5,
            key="sample_rows_slider"
        )
        
        if st.button("🚀 加载示例数据", key="load_sample_data"):
            sample_data = generate_sample_data(sample_type, sample_rows)
            st.session_state.table_data = sample_data
            st.success(f"✅ 已加载 {sample_type} 数据 ({len(sample_data)} 行)")
            st.rerun()
        
        st.divider()
        
        # 文件上传
        st.header("📁 文件导入")
        uploaded_file = st.file_uploader(
            "上传数据文件",
            type=['csv', 'xlsx', 'json'],
            key="main_file_uploader"
        )
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                elif uploaded_file.name.endswith('.xlsx'):
                    df = pd.read_excel(uploaded_file)
                elif uploaded_file.name.endswith('.json'):
                    df = pd.read_json(uploaded_file)
                
                st.session_state.table_data = df
                st.success(f"✅ 成功导入 {len(df)} 行 × {len(df.columns)} 列数据")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ 文件导入失败: {str(e)}")
        
        st.divider()
        
        # 操作控制
        st.header("🎛️ 操作控制")
        
        if st.button("🧹 清理数据", key="clean_data_btn"):
            if not st.session_state.table_data.empty:
                # 清理数据
                cleaned = st.session_state.table_data.copy()
                
                # 移除完全空的行
                cleaned = cleaned.dropna(how='all')
                
                # 清理字符串列
                for col in cleaned.select_dtypes(include=['object']).columns:
                    cleaned[col] = cleaned[col].astype(str).str.strip()
                    cleaned[col] = cleaned[col].replace('nan', np.nan)
                
                st.session_state.table_data = cleaned.reset_index(drop=True)
                st.success("✅ 数据清理完成")
                st.rerun()
        
        if st.button("🗑️ 清空所有数据", key="clear_all_data_btn"):
            st.session_state.table_data = pd.DataFrame()
            st.session_state.filtered_data = pd.DataFrame()
            st.success("✅ 所有数据已清空")
            st.rerun()
        
        # 当前状态显示
        if not st.session_state.table_data.empty:
            st.divider()
            st.header("📊 当前状态")
            st.metric("数据行数", len(st.session_state.table_data))
            st.metric("数据列数", len(st.session_state.table_data.columns))


def main():
    """主函数"""
    # 初始化
    init_session_state()
    
    # 渲染侧边栏
    render_sidebar()
    
    # 主标题
    st.title("🤖 AI智能表格系统")
    st.markdown("""
    **功能完整的数据表格解决方案** | 支持动态编辑、智能分析、条件格式化、数据导出等功能
    
    ---
    """)
    
    # 功能特性展示
    if st.session_state.table_data.empty:
        st.markdown("""
        <div class="feature-box">
            <h3>🌟 主要功能特性</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 1rem;">
                <div>✅ <strong>动态编辑</strong><br>实时添加行和列</div>
                <div>🔍 <strong>智能搜索</strong><br>全文搜索和高级筛选</div>
                <div>📊 <strong>数据分组</strong><br>多维度数据分析</div>
                <div>🎨 <strong>条件格式化</strong><br>数据可视化和颜色映射</div>
                <div>🌳 <strong>树结构</strong><br>层级数据展示</div>
                <div>📤 <strong>多格式导出</strong><br>CSV、Excel、JSON等</div>
                <div>🔌 <strong>模块化设计</strong><br>易于集成到其他系统</div>
                <div>🧠 <strong>智能分析</strong><br>数据质量检查和洞察</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        ### 🚀 开始使用
        
        **方式一**: 从侧边栏加载示例数据快速体验
        
        **方式二**: 上传您自己的CSV、Excel或JSON文件
        
        **方式三**: 手动创建表格和数据
        """)
        
        # 快速开始按钮
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("👥 员工管理示例", key="quick_employee"):
                sample_data = generate_sample_data("员工管理", 25)
                st.session_state.table_data = sample_data
                st.rerun()
        
        with col2:
            if st.button("💰 销售数据示例", key="quick_sales"):
                sample_data = generate_sample_data("销售数据", 30)
                st.session_state.table_data = sample_data
                st.rerun()
        
        with col3:
            if st.button("📋 项目管理示例", key="quick_project"):
                sample_data = generate_sample_data("项目管理", 20)
                st.session_state.table_data = sample_data
                st.rerun()
        
        return
    
    # 获取当前数据
    current_data = st.session_state.table_data.copy()
    
    # 工具栏
    st.markdown("### 🛠️ 快速操作")
    
    toolbar_col1, toolbar_col2, toolbar_col3, toolbar_col4, toolbar_col5 = st.columns(5)
    
    with toolbar_col1:
        if st.button("➕ 添加行", key="add_row_main"):
            new_row = {col: "" for col in current_data.columns}
            new_row_df = pd.DataFrame([new_row])
            st.session_state.table_data = pd.concat([st.session_state.table_data, new_row_df], ignore_index=True)
            st.success("✅ 已添加新行")
            st.rerun()
    
    with toolbar_col2:
        if st.button("📝 添加列", key="add_col_main"):
            new_col_name = st.text_input("新列名", key="new_col_name_input")
            if new_col_name:
                st.session_state.table_data[new_col_name] = ""
                st.success(f"✅ 已添加列: {new_col_name}")
                st.rerun()
    
    with toolbar_col3:
        if st.button("📊 数据分析", key="show_analysis"):
            st.session_state.show_analysis = not st.session_state.get('show_analysis', False)
            st.rerun()
    
    with toolbar_col4:
        if st.button("🎨 格式化", key="show_formatting"):
            st.session_state.show_formatting = not st.session_state.get('show_formatting', False)
            st.rerun()
    
    with toolbar_col5:
        if st.button("📤 导出", key="show_export"):
            st.session_state.show_export = not st.session_state.get('show_export', False)
            st.rerun()
    
    st.divider()
    
    # 搜索和筛选
    filtered_data = render_advanced_search(current_data)
    
    # 数据分析面板
    if st.session_state.get('show_analysis', False):
        render_grouping_analysis(filtered_data)
        render_data_insights(filtered_data)
    
    # 格式化面板
    if st.session_state.get('show_formatting', False):
        render_conditional_formatting_panel(filtered_data)
    
    # 导出面板
    if st.session_state.get('show_export', False):
        render_export_panel(filtered_data)
    
    # 主数据表格
    st.markdown("### 📊 数据表格")
    
    # 显示筛选信息
    if len(filtered_data) != len(current_data):
        st.info(f"🔍 当前显示: {len(filtered_data)} / {len(current_data)} 行数据")
    
    # 渲染表格
    edited_data = render_data_editor_with_config(filtered_data)
    
    # 更新原始数据（如果是直接编辑而非筛选结果）
    if len(filtered_data) == len(current_data) and not edited_data.equals(filtered_data):
        st.session_state.table_data = edited_data
        st.markdown("""
        <div class="success-box">
            <strong>✅ 数据已更新</strong> - 您的编辑已保存
        </div>
        """, unsafe_allow_html=True)
    
    # 页脚信息
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <h4>🤖 AI智能表格系统</h4>
        <p><em>模块化设计 • 易于集成 • 功能丰富 • 用户友好</em></p>
        <p>💡 <strong>集成提示</strong>: 本系统可轻松集成到您的业务应用中，支持自定义配置和扩展</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main() 