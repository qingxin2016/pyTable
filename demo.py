"""
AI表格系统演示应用
展示主要功能的简化版本
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import plotly.express as px
import json
from typing import Dict, List, Any, Optional


# 页面配置
st.set_page_config(
    page_title="AI智能表格系统",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
.main > div {
    padding-top: 1rem;
}

.stButton > button {
    width: 100%;
    border-radius: 8px;
    border: 1px solid #e0e0e0;
    background-color: #ffffff;
    color: #333333;
    padding: 0.5rem 1rem;
    font-weight: 500;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background-color: #f8f9fa;
    border-color: #007bff;
    color: #007bff;
}

.metric-card {
    background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin: 0.5rem 0;
}

.success-box {
    background-color: #d4edda;
    color: #155724;
    padding: 0.75rem;
    border-radius: 8px;
    border-left: 4px solid #28a745;
    margin: 1rem 0;
}

.info-box {
    background-color: #d1ecf1;
    color: #0c5460;
    padding: 0.75rem;
    border-radius: 8px;
    border-left: 4px solid #17a2b8;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """初始化session state"""
    if 'table_data' not in st.session_state:
        st.session_state.table_data = pd.DataFrame()
    
    if 'column_configs' not in st.session_state:
        st.session_state.column_configs = {}
    
    if 'show_search' not in st.session_state:
        st.session_state.show_search = False
    
    if 'show_filters' not in st.session_state:
        st.session_state.show_filters = False
    
    if 'show_formatting' not in st.session_state:
        st.session_state.show_formatting = False


def generate_sample_data(data_type: str, num_rows: int = 50) -> pd.DataFrame:
    """生成示例数据"""
    np.random.seed(42)
    
    if data_type == "员工管理":
        departments = ["技术部", "销售部", "市场部", "人事部", "财务部"]
        positions = ["经理", "专员", "主管", "总监", "助理"]
        
        data = {
            "员工ID": [f"EMP{1000 + i}" for i in range(num_rows)],
            "姓名": [f"员工{i+1}" for i in range(num_rows)],
            "部门": np.random.choice(departments, num_rows),
            "职位": np.random.choice(positions, num_rows),
            "薪资": np.random.randint(5000, 50000, num_rows),
            "入职日期": pd.date_range(start='2020-01-01', periods=num_rows, freq='D'),
            "年龄": np.random.randint(22, 60, num_rows),
            "绩效评分": np.random.uniform(1, 5, num_rows).round(1),
            "项目完成度": np.random.randint(0, 101, num_rows),
            "在职状态": np.random.choice(["在职", "离职"], num_rows, p=[0.9, 0.1])
        }
    
    elif data_type == "销售数据":
        products = ["产品A", "产品B", "产品C", "产品D", "产品E"]
        regions = ["华北", "华东", "华南", "华中"]
        
        data = {
            "订单ID": [f"ORD{10000 + i}" for i in range(num_rows)],
            "产品名称": np.random.choice(products, num_rows),
            "销售区域": np.random.choice(regions, num_rows),
            "订单日期": pd.date_range(start='2024-01-01', periods=num_rows, freq='D'),
            "数量": np.random.randint(1, 100, num_rows),
            "单价": np.random.uniform(10, 1000, num_rows).round(2),
            "客户满意度": np.random.randint(1, 6, num_rows),
            "是否新客户": np.random.choice([True, False], num_rows)
        }
        
        df = pd.DataFrame(data)
        df["总金额"] = (df["数量"] * df["单价"]).round(2)
        return df
    
    elif data_type == "项目管理":
        project_types = ["Web开发", "移动应用", "数据分析", "AI/ML"]
        priorities = ["高", "中", "低"]
        statuses = ["计划中", "进行中", "已完成", "暂停"]
        
        data = {
            "项目ID": [f"PROJ{2000 + i}" for i in range(num_rows)],
            "项目名称": [f"项目{i+1}" for i in range(num_rows)],
            "项目类型": np.random.choice(project_types, num_rows),
            "优先级": np.random.choice(priorities, num_rows),
            "状态": np.random.choice(statuses, num_rows),
            "开始日期": pd.date_range(start='2024-01-01', periods=num_rows, freq='W'),
            "预算": np.random.randint(10000, 500000, num_rows),
            "完成百分比": np.random.randint(0, 101, num_rows),
            "团队规模": np.random.randint(2, 15, num_rows),
            "风险等级": np.random.choice(["低", "中", "高"], num_rows)
        }
    
    else:
        # 默认数据
        data = {
            "ID": range(1, num_rows + 1),
            "名称": [f"项目{i}" for i in range(1, num_rows + 1)],
            "值": np.random.randint(1, 100, num_rows),
            "日期": pd.date_range(start='2024-01-01', periods=num_rows, freq='D'),
            "状态": np.random.choice(["活跃", "非活跃"], num_rows)
        }
    
    return pd.DataFrame(data)


def render_data_editor(df: pd.DataFrame) -> pd.DataFrame:
    """渲染数据编辑器"""
    if df.empty:
        st.info("📝 表格为空，请加载示例数据或创建新的列和行")
        return df
    
    # 构建列配置
    column_config = {}
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            column_config[col] = st.column_config.NumberColumn(
                label=col,
                help=f"数值列: {col}"
            )
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            column_config[col] = st.column_config.DateColumn(
                label=col,
                format="YYYY-MM-DD"
            )
        elif col in ["完成百分比", "项目完成度"] or "百分比" in col or "完成度" in col:
            column_config[col] = st.column_config.ProgressColumn(
                label=col,
                min_value=0,
                max_value=100,
                format="%d%%"
            )
        elif col in ["在职状态", "是否新客户", "是否管理岗"] or col.startswith("是否"):
            column_config[col] = st.column_config.CheckboxColumn(label=col)
    
    # 数据编辑器
    edited_df = st.data_editor(
        df,
        column_config=column_config,
        num_rows="dynamic",
        use_container_width=True,
        key="main_data_editor"
    )
    
    return edited_df


def render_search_and_filter(df: pd.DataFrame) -> pd.DataFrame:
    """渲染搜索和筛选功能"""
    if df.empty:
        return df
    
    # 快速搜索
    search_query = st.text_input(
        "🔍 快速搜索（搜索所有列）",
        key="quick_search",
        placeholder="输入关键词进行搜索..."
    )
    
    filtered_df = df.copy()
    
    if search_query:
        # 在所有列中搜索
        mask = pd.Series([False] * len(df))
        for col in df.columns:
            mask |= df[col].astype(str).str.contains(search_query, case=False, na=False)
        filtered_df = df[mask]
        
        if len(filtered_df) != len(df):
            st.info(f"🔍 搜索结果: {len(filtered_df)} / {len(df)} 行")
    
    # 高级筛选
    with st.expander("🎯 高级筛选"):
        if not filtered_df.empty:
            filter_column = st.selectbox(
                "选择筛选列",
                options=filtered_df.columns.tolist(),
                key="filter_column"
            )
            
            filter_type = st.selectbox(
                "筛选类型",
                options=["包含", "等于", "大于", "小于", "介于"],
                key="filter_type"
            )
            
            if filter_type == "包含":
                filter_value = st.text_input("筛选值", key="filter_value")
                if filter_value:
                    mask = filtered_df[filter_column].astype(str).str.contains(filter_value, case=False, na=False)
                    filtered_df = filtered_df[mask]
            
            elif filter_type == "等于":
                unique_values = filtered_df[filter_column].unique()
                filter_value = st.selectbox("选择值", options=unique_values, key="filter_select")
                if filter_value is not None:
                    filtered_df = filtered_df[filtered_df[filter_column] == filter_value]
            
            elif filter_type in ["大于", "小于"]:
                if pd.api.types.is_numeric_dtype(filtered_df[filter_column]):
                    filter_value = st.number_input("筛选值", key="filter_number")
                    if filter_type == "大于":
                        filtered_df = filtered_df[filtered_df[filter_column] > filter_value]
                    else:
                        filtered_df = filtered_df[filtered_df[filter_column] < filter_value]
            
            elif filter_type == "介于":
                if pd.api.types.is_numeric_dtype(filtered_df[filter_column]):
                    col1, col2 = st.columns(2)
                    with col1:
                        min_val = st.number_input("最小值", key="filter_min")
                    with col2:
                        max_val = st.number_input("最大值", key="filter_max")
                    
                    if min_val < max_val:
                        filtered_df = filtered_df[
                            (filtered_df[filter_column] >= min_val) & 
                            (filtered_df[filter_column] <= max_val)
                        ]
    
    return filtered_df


def render_grouping_and_sorting(df: pd.DataFrame) -> pd.DataFrame:
    """渲染分组和排序功能"""
    if df.empty:
        return df
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 排序功能
        st.subheader("↕️ 数据排序")
        sort_columns = st.multiselect(
            "选择排序列",
            options=df.columns.tolist(),
            key="sort_columns"
        )
        
        if sort_columns:
            ascending = st.radio(
                "排序方向",
                options=["升序", "降序"],
                key="sort_direction"
            ) == "升序"
            
            if st.button("应用排序", key="apply_sort"):
                df = df.sort_values(by=sort_columns, ascending=ascending)
                st.success(f"✅ 已按 {', '.join(sort_columns)} 排序")
    
    with col2:
        # 分组功能
        st.subheader("📊 数据分组")
        group_columns = st.multiselect(
            "选择分组列",
            options=df.columns.tolist(),
            key="group_columns"
        )
        
        if group_columns:
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_columns:
                agg_column = st.selectbox(
                    "聚合列",
                    options=numeric_columns,
                    key="agg_column"
                )
                
                agg_function = st.selectbox(
                    "聚合函数",
                    options=["sum", "mean", "count", "min", "max"],
                    key="agg_function"
                )
                
                if st.button("应用分组", key="apply_group"):
                    if agg_function == "count":
                        grouped_df = df.groupby(group_columns).size().reset_index(name='计数')
                    else:
                        grouped_df = df.groupby(group_columns)[agg_column].agg(agg_function).reset_index()
                    
                    st.success(f"✅ 已按 {', '.join(group_columns)} 分组")
                    return grouped_df
    
    return df


def render_conditional_formatting(df: pd.DataFrame):
    """渲染条件格式化"""
    if df.empty:
        return
    
    st.subheader("🎨 条件格式化")
    
    # 数值列色阶
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if numeric_columns:
        with st.expander("📊 数值列色阶显示"):
            color_column = st.selectbox(
                "选择数值列",
                options=numeric_columns,
                key="color_scale_column"
            )
            
            colorscale = st.selectbox(
                "色阶样式",
                options=["Blues", "Reds", "Greens", "Viridis", "Plasma", "RdYlBu"],
                key="colorscale"
            )
            
            if st.button("应用色阶", key="apply_colorscale"):
                # 创建色阶图表
                fig = px.bar(
                    df.reset_index(),
                    x='index',
                    y=color_column,
                    color=color_column,
                    color_continuous_scale=colorscale,
                    title=f"{color_column} 数据分布"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
    
    # 状态高亮
    status_columns = [col for col in df.columns if any(keyword in col.lower() for keyword in ['状态', 'status', '级别', 'level'])]
    
    if status_columns:
        with st.expander("🚨 状态高亮显示"):
            status_column = st.selectbox(
                "选择状态列",
                options=status_columns,
                key="status_column"
            )
            
            unique_values = df[status_column].unique()
            
            # 为每个状态值分配颜色
            colors = px.colors.qualitative.Set3[:len(unique_values)]
            color_mapping = dict(zip(unique_values, colors))
            
            st.write("**状态颜色映射:**")
            for status, color in color_mapping.items():
                st.markdown(f"<span style='background-color: {color}; padding: 2px 8px; border-radius: 4px;'>{status}</span>", unsafe_allow_html=True)


def render_statistics_panel(df: pd.DataFrame):
    """渲染统计面板"""
    if df.empty:
        return
    
    with st.expander("📈 数据统计", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>📊 总行数</h3>
                <h2>{}</h2>
            </div>
            """.format(len(df)), unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>📋 总列数</h3>
                <h2>{}</h2>
            </div>
            """.format(len(df.columns)), unsafe_allow_html=True)
        
        with col3:
            null_count = df.isnull().sum().sum()
            st.markdown("""
            <div class="metric-card">
                <h3>❓ 空值数</h3>
                <h2>{}</h2>
            </div>
            """.format(null_count), unsafe_allow_html=True)
        
        with col4:
            memory_usage = df.memory_usage(deep=True).sum() / 1024
            st.markdown("""
            <div class="metric-card">
                <h3>💾 内存</h3>
                <h2>{:.1f} KB</h2>
            </div>
            """.format(memory_usage), unsafe_allow_html=True)
        
        # 列统计
        st.markdown("### 📊 列详细统计")
        
        for col in df.columns:
            with st.expander(f"📋 {col}"):
                col_info1, col_info2 = st.columns(2)
                
                with col_info1:
                    st.write(f"**数据类型**: {df[col].dtype}")
                    st.write(f"**空值数量**: {df[col].isnull().sum()}")
                    st.write(f"**唯一值数**: {df[col].nunique()}")
                
                with col_info2:
                    if pd.api.types.is_numeric_dtype(df[col]):
                        st.write(f"**平均值**: {df[col].mean():.2f}")
                        st.write(f"**最小值**: {df[col].min()}")
                        st.write(f"**最大值**: {df[col].max()}")
                    else:
                        most_common = df[col].mode()
                        if not most_common.empty:
                            st.write(f"**最常见值**: {most_common.iloc[0]}")
                        st.write(f"**平均长度**: {df[col].astype(str).str.len().mean():.1f}")


def render_export_options(df: pd.DataFrame):
    """渲染导出选项"""
    if df.empty:
        return
    
    with st.expander("📤 数据导出"):
        col1, col2 = st.columns(2)
        
        with col1:
            export_format = st.selectbox(
                "导出格式",
                options=["CSV", "Excel", "JSON"],
                key="export_format"
            )
        
        with col2:
            filename = st.text_input(
                "文件名（可选）",
                placeholder="自定义文件名",
                key="export_filename"
            )
        
        if st.button("🚀 导出数据", key="export_data"):
            try:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                
                if export_format == "CSV":
                    csv_data = df.to_csv(index=False, encoding='utf-8-sig')
                    st.download_button(
                        label="📥 下载 CSV 文件",
                        data=csv_data,
                        file_name=f"{filename or 'export'}_{timestamp}.csv",
                        mime="text/csv"
                    )
                
                elif export_format == "Excel":
                    import io
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
                        df.to_excel(writer, sheet_name='数据', index=False)
                    
                    st.download_button(
                        label="📥 下载 Excel 文件",
                        data=buffer.getvalue(),
                        file_name=f"{filename or 'export'}_{timestamp}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                
                elif export_format == "JSON":
                    json_data = df.to_json(orient='records', force_ascii=False, indent=2)
                    st.download_button(
                        label="📥 下载 JSON 文件",
                        data=json_data,
                        file_name=f"{filename or 'export'}_{timestamp}.json",
                        mime="application/json"
                    )
                
                st.success("✅ 导出成功！")
                
            except Exception as e:
                st.error(f"❌ 导出失败: {str(e)}")


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.title("🛠️ 控制面板")
        
        # 示例数据加载
        st.header("📋 示例数据")
        
        data_type = st.selectbox(
            "选择数据类型",
            options=["员工管理", "销售数据", "项目管理"],
            key="sample_data_type"
        )
        
        num_rows = st.slider(
            "数据行数",
            min_value=10,
            max_value=100,
            value=30,
            step=5,
            key="sample_rows"
        )
        
        if st.button("🚀 加载示例数据", key="load_sample"):
            sample_data = generate_sample_data(data_type, num_rows)
            st.session_state.table_data = sample_data
            st.success(f"✅ 已加载 {data_type} 数据")
            st.rerun()
        
        st.divider()
        
        # 文件上传
        st.header("📂 文件导入")
        uploaded_file = st.file_uploader(
            "上传数据文件",
            type=['csv', 'xlsx'],
            key="file_upload"
        )
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                elif uploaded_file.name.endswith('.xlsx'):
                    df = pd.read_excel(uploaded_file)
                
                st.session_state.table_data = df
                st.success(f"✅ 成功导入 {len(df)} 行数据")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ 导入失败: {str(e)}")
        
        st.divider()
        
        # 面板控制
        st.header("🎛️ 功能面板")
        
        if st.button("🔍 切换搜索面板", key="toggle_search"):
            st.session_state.show_search = not st.session_state.show_search
            st.rerun()
        
        if st.button("🎨 切换格式面板", key="toggle_formatting"):
            st.session_state.show_formatting = not st.session_state.show_formatting
            st.rerun()
        
        if st.button("🗑️ 清空数据", key="clear_all_data"):
            st.session_state.table_data = pd.DataFrame()
            st.session_state.column_configs = {}
            st.success("✅ 数据已清空")
            st.rerun()


def main():
    """主函数"""
    # 初始化
    init_session_state()
    
    # 侧边栏
    render_sidebar()
    
    # 主标题
    st.title("🤖 AI智能表格系统")
    st.markdown("""
    **功能丰富的数据表格解决方案** | 支持动态编辑、智能筛选、条件格式化、数据导出等
    """)
    
    # 工具栏
    st.markdown("### 🛠️ 快速操作")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if st.button("➕ 添加行", key="add_row"):
            if not st.session_state.table_data.empty:
                new_row = {col: "" for col in st.session_state.table_data.columns}
                new_row_df = pd.DataFrame([new_row])
                st.session_state.table_data = pd.concat([st.session_state.table_data, new_row_df], ignore_index=True)
                st.success("✅ 已添加新行")
                st.rerun()
            else:
                st.warning("请先加载数据或创建列")
    
    with col2:
        if st.button("📝 添加列", key="add_column"):
            column_name = st.text_input("新列名", key="new_column_name_input")
            if column_name and not st.session_state.table_data.empty:
                st.session_state.table_data[column_name] = ""
                st.success(f"✅ 已添加列: {column_name}")
                st.rerun()
    
    with col3:
        if st.button("🧹 清理数据", key="clean_data"):
            if not st.session_state.table_data.empty:
                # 移除空行和清理空格
                cleaned = st.session_state.table_data.dropna(how='all')
                for col in cleaned.select_dtypes(include=['object']).columns:
                    cleaned[col] = cleaned[col].astype(str).str.strip()
                st.session_state.table_data = cleaned.reset_index(drop=True)
                st.success("✅ 数据已清理")
                st.rerun()
    
    with col4:
        if st.button("📊 数据统计", key="show_stats"):
            st.session_state.show_stats = not st.session_state.get('show_stats', False)
            st.rerun()
    
    with col5:
        if st.button("📤 导出数据", key="show_export"):
            st.session_state.show_export = not st.session_state.get('show_export', False)
            st.rerun()
    
    st.divider()
    
    # 获取当前数据
    current_data = st.session_state.table_data.copy()
    
    # 搜索和筛选
    if st.session_state.show_search:
        with st.container():
            current_data = render_search_and_filter(current_data)
    
    # 分组和排序
    current_data = render_grouping_and_sorting(current_data)
    
    # 条件格式化
    if st.session_state.show_formatting:
        render_conditional_formatting(current_data)
    
    # 主数据表格
    st.markdown("### 📊 数据表格")
    
    if not current_data.empty:
        edited_data = render_data_editor(current_data)
        
        # 更新session state（只有在编辑原始数据时）
        if not st.session_state.show_search and len(st.session_state.get('group_columns', [])) == 0:
            st.session_state.table_data = edited_data
    else:
        st.markdown("""
        <div class="info-box">
            <h4>🎯 开始使用</h4>
            <p>1. 从侧边栏加载示例数据，或上传您的数据文件</p>
            <p>2. 使用工具栏添加行和列</p>
            <p>3. 启用搜索、分组、格式化等高级功能</p>
            <p>4. 导出处理后的数据</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 统计面板
    if st.session_state.get('show_stats', False):
        render_statistics_panel(current_data)
    
    # 导出面板
    if st.session_state.get('show_export', False):
        render_export_options(current_data)
    
    # 页脚
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>🤖 <strong>AI智能表格系统</strong> | 模块化设计，易于集成到其他系统</p>
        <p><em>支持动态编辑、智能分析、多格式导出</em></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main() 