"""
AI表格核心组件
集成所有表格功能的主要组件
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import json
from datetime import datetime, date
import plotly.express as px
from streamlit_sortables import sort_items

from .column_types import ColumnType, ColumnConfig
from .filters import TableFilter, FilterCondition
from .formatters import TableFormatter, FormatCondition
from ..utils.data_handler import DataHandler
from ..utils.export import ExportManager


class AITable:
    """AI表格主类"""
    
    def __init__(self, initial_data: pd.DataFrame = None):
        """初始化表格"""
        self.data = initial_data if initial_data is not None else DataHandler.create_empty_dataframe()
        self.column_configs: Dict[str, ColumnConfig] = {}
        self.filter = TableFilter()
        self.formatter = TableFormatter()
        self.data_handler = DataHandler()
        self.export_manager = ExportManager()
        self.tree_mode = False
        self.tree_parent_col = None
        self.tree_child_col = None
        
        # 初始化session state
        if 'ai_table_data' not in st.session_state:
            st.session_state.ai_table_data = self.data.copy()
        if 'ai_table_column_configs' not in st.session_state:
            st.session_state.ai_table_column_configs = {}
        if 'ai_table_sort_order' not in st.session_state:
            st.session_state.ai_table_sort_order = []
        if 'ai_table_group_by' not in st.session_state:
            st.session_state.ai_table_group_by = []
    
    def load_data(self, data: pd.DataFrame):
        """加载数据"""
        self.data = data.copy()
        st.session_state.ai_table_data = self.data.copy()
    
    def get_current_data(self) -> pd.DataFrame:
        """获取当前数据"""
        return st.session_state.ai_table_data.copy()
    
    def add_column_config(self, column_name: str, config: ColumnConfig):
        """添加列配置"""
        self.column_configs[column_name] = config
        st.session_state.ai_table_column_configs[column_name] = config
    
    def render_toolbar(self) -> bool:
        """渲染工具栏"""
        changed = False
        
        st.markdown("### 🛠️ 表格工具栏")
        
        # 主要操作按钮
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("➕ 新建行", key="add_row_btn"):
                st.session_state.ai_table_data = self.data_handler.add_row(
                    st.session_state.ai_table_data
                )
                changed = True
        
        with col2:
            if st.button("📝 新建列", key="add_col_btn"):
                st.session_state.show_add_column = True
        
        with col3:
            if st.button("🔍 搜索", key="search_btn"):
                st.session_state.show_search = True
        
        with col4:
            if st.button("📊 分组", key="group_btn"):
                st.session_state.show_grouping = True
        
        with col5:
            if st.button("🎨 格式化", key="format_btn"):
                st.session_state.show_formatting = True
        
        return changed
    
    def render_add_column_dialog(self) -> bool:
        """渲染添加列对话框"""
        if not st.session_state.get('show_add_column', False):
            return False
        
        changed = False
        
        with st.form("add_column_form"):
            st.markdown("#### 新建列")
            
            col1, col2 = st.columns(2)
            
            with col1:
                column_name = st.text_input("列名", key="new_column_name")
                column_type = st.selectbox(
                    "列类型",
                    options=[ct.value for ct in ColumnType],
                    key="new_column_type"
                )
                
                width = st.number_input("列宽（像素）", min_value=50, max_value=500, value=120, key="new_column_width")
                required = st.checkbox("必填字段", key="new_column_required")
            
            with col2:
                default_value = st.text_input("默认值", key="new_column_default")
                help_text = st.text_area("帮助文本", key="new_column_help")
                
                # 根据列类型显示特定选项
                column_type_enum = ColumnType(column_type)
                options = None
                min_value = None
                max_value = None
                step = None
                
                if column_type_enum in [ColumnType.SELECT, ColumnType.MULTISELECT]:
                    options_text = st.text_area("选项（每行一个）", key="new_column_options")
                    options = [opt.strip() for opt in options_text.split('\n') if opt.strip()]
                
                elif column_type_enum in [ColumnType.NUMBER, ColumnType.INTEGER, ColumnType.RATING]:
                    min_value = st.number_input("最小值", key="new_column_min")
                    max_value = st.number_input("最大值", key="new_column_max")
                    if column_type_enum != ColumnType.RATING:
                        step = st.number_input("步长", value=1.0 if column_type_enum == ColumnType.NUMBER else 1, key="new_column_step")
            
            col_submit, col_cancel = st.columns(2)
            
            with col_submit:
                if st.form_submit_button("✅ 添加列"):
                    if column_name.strip():
                        # 创建列配置
                        config = ColumnConfig(
                            name=column_name,
                            type=column_type_enum,
                            width=width,
                            options=options,
                            min_value=min_value,
                            max_value=max_value,
                            step=step,
                            required=required,
                            default_value=default_value if default_value else None,
                            help_text=help_text if help_text else None
                        )
                        
                        # 添加列到数据
                        st.session_state.ai_table_data = self.data_handler.add_column(
                            st.session_state.ai_table_data,
                            column_name,
                            default_value
                        )
                        
                        # 保存列配置
                        st.session_state.ai_table_column_configs[column_name] = config
                        
                        st.session_state.show_add_column = False
                        changed = True
                        st.success(f"✅ 成功添加列: {column_name}")
                    else:
                        st.error("列名不能为空")
            
            with col_cancel:
                if st.form_submit_button("❌ 取消"):
                    st.session_state.show_add_column = False
        
        return changed
    
    def render_search_panel(self) -> pd.DataFrame:
        """渲染搜索面板"""
        current_data = st.session_state.ai_table_data
        
        if not st.session_state.get('show_search', False):
            return current_data
        
        with st.expander("🔍 搜索和筛选", expanded=True):
            # 快速搜索
            search_query = st.text_input(
                "快速搜索（搜索所有列）",
                key="quick_search",
                placeholder="输入搜索关键词..."
            )
            
            if search_query:
                current_data = self.data_handler.search_data(current_data, search_query)
            
            # 高级筛选
            filter_changed = self.filter.render_filter_ui(current_data, "main_filter")
            if filter_changed or self.filter.conditions:
                current_data = self.filter.apply_filters(current_data)
            
            # 显示筛选结果统计
            if len(current_data) != len(st.session_state.ai_table_data):
                st.info(f"🔍 筛选结果: {len(current_data)} / {len(st.session_state.ai_table_data)} 行")
        
        return current_data
    
    def render_grouping_panel(self, data: pd.DataFrame) -> pd.DataFrame:
        """渲染分组面板"""
        if not st.session_state.get('show_grouping', False):
            return data
        
        with st.expander("📊 数据分组", expanded=True):
            if data.empty:
                st.warning("没有数据可供分组")
                return data
            
            # 分组列选择
            group_columns = st.multiselect(
                "选择分组列",
                options=data.columns.tolist(),
                default=st.session_state.ai_table_group_by,
                key="group_columns_select"
            )
            
            if group_columns != st.session_state.ai_table_group_by:
                st.session_state.ai_table_group_by = group_columns
            
            if group_columns:
                # 聚合函数选择
                numeric_columns = data.select_dtypes(include=[np.number]).columns.tolist()
                agg_functions = {}
                
                if numeric_columns:
                    st.write("**数值列聚合方式:**")
                    for col in numeric_columns:
                        if col not in group_columns:
                            agg_func = st.selectbox(
                                f"{col}",
                                options=["sum", "mean", "count", "min", "max", "std"],
                                key=f"agg_{col}"
                            )
                            agg_functions[col] = agg_func
                
                # 应用分组
                if st.button("应用分组", key="apply_grouping"):
                    grouped_data = self.data_handler.group_data(data, group_columns, agg_functions)
                    return grouped_data
            
            # 清除分组
            if st.button("清除分组", key="clear_grouping"):
                st.session_state.ai_table_group_by = []
                return st.session_state.ai_table_data
        
        return data
    
    def render_sorting_panel(self, data: pd.DataFrame) -> pd.DataFrame:
        """渲染排序面板"""
        with st.expander("↕️ 数据排序"):
            if data.empty:
                st.warning("没有数据可供排序")
                return data
            
            # 多列排序
            sort_columns = st.multiselect(
                "选择排序列（按优先级顺序）",
                options=data.columns.tolist(),
                default=st.session_state.ai_table_sort_order,
                key="sort_columns_select"
            )
            
            if sort_columns != st.session_state.ai_table_sort_order:
                st.session_state.ai_table_sort_order = sort_columns
            
            if sort_columns:
                # 排序方向设置
                ascending = []
                st.write("**排序方向:**")
                cols = st.columns(len(sort_columns))
                
                for i, col in enumerate(sort_columns):
                    with cols[i]:
                        asc = st.radio(
                            f"{col}",
                            options=["升序", "降序"],
                            key=f"sort_dir_{col}_{i}"
                        )
                        ascending.append(asc == "升序")
                
                # 应用排序
                if st.button("应用排序", key="apply_sorting"):
                    sorted_data = self.data_handler.sort_data(data, sort_columns, ascending)
                    return sorted_data
            
            # 清除排序
            if st.button("清除排序", key="clear_sorting"):
                st.session_state.ai_table_sort_order = []
                return st.session_state.ai_table_data
        
        return data
    
    def render_tree_panel(self, data: pd.DataFrame) -> pd.DataFrame:
        """渲染树结构面板"""
        with st.expander("🌳 树结构视图"):
            if data.empty:
                st.warning("没有数据可供树结构展示")
                return data
            
            enable_tree = st.checkbox(
                "启用树结构模式",
                value=self.tree_mode,
                key="enable_tree_mode"
            )
            
            if enable_tree:
                col1, col2 = st.columns(2)
                
                with col1:
                    parent_col = st.selectbox(
                        "父级列",
                        options=data.columns.tolist(),
                        key="tree_parent_col"
                    )
                
                with col2:
                    child_col = st.selectbox(
                        "子级列",
                        options=data.columns.tolist(),
                        key="tree_child_col"
                    )
                
                if parent_col and child_col and parent_col != child_col:
                    if st.button("生成树结构", key="generate_tree"):
                        self.tree_mode = True
                        self.tree_parent_col = parent_col
                        self.tree_child_col = child_col
                        
                        tree_data = self.data_handler.create_tree_structure(
                            data, parent_col, child_col
                        )
                        return tree_data
            else:
                self.tree_mode = False
                self.tree_parent_col = None
                self.tree_child_col = None
        
        return data
    
    def render_data_editor(self, data: pd.DataFrame) -> pd.DataFrame:
        """渲染数据编辑器"""
        if data.empty:
            st.info("表格为空，请添加列和行数据")
            return data
        
        # 构建列配置用于data_editor
        column_config = {}
        for col in data.columns:
            if col in st.session_state.ai_table_column_configs:
                config = st.session_state.ai_table_column_configs[col]
                
                if config.type == ColumnType.SELECT and config.options:
                    column_config[col] = st.column_config.SelectboxColumn(
                        label=config.name,
                        width=config.width,
                        options=config.options,
                        required=config.required,
                        help=config.help_text
                    )
                elif config.type == ColumnType.NUMBER:
                    column_config[col] = st.column_config.NumberColumn(
                        label=config.name,
                        width=config.width,
                        min_value=config.min_value,
                        max_value=config.max_value,
                        step=config.step,
                        format=config.format,
                        help=config.help_text
                    )
                elif config.type == ColumnType.DATE:
                    column_config[col] = st.column_config.DateColumn(
                        label=config.name,
                        width=config.width,
                        format="YYYY-MM-DD",
                        help=config.help_text
                    )
                elif config.type == ColumnType.DATETIME:
                    column_config[col] = st.column_config.DatetimeColumn(
                        label=config.name,
                        width=config.width,
                        format="YYYY-MM-DD HH:mm:ss",
                        help=config.help_text
                    )
                elif config.type == ColumnType.BOOLEAN:
                    column_config[col] = st.column_config.CheckboxColumn(
                        label=config.name,
                        width=config.width,
                        help=config.help_text
                    )
                elif config.type == ColumnType.URL:
                    column_config[col] = st.column_config.LinkColumn(
                        label=config.name,
                        width=config.width,
                        help=config.help_text
                    )
                elif config.type == ColumnType.PROGRESS:
                    column_config[col] = st.column_config.ProgressColumn(
                        label=config.name,
                        width=config.width,
                        min_value=0,
                        max_value=100,
                        format="%d%%",
                        help=config.help_text
                    )
        
        # 数据编辑器
        edited_data = st.data_editor(
            data,
            column_config=column_config,
            num_rows="dynamic",
            use_container_width=True,
            key="main_data_editor"
        )
        
        # 检查数据是否有变化
        if not edited_data.equals(data):
            st.session_state.ai_table_data = edited_data.copy()
            return edited_data
        
        return data
    
    def render_column_operations(self) -> bool:
        """渲染列操作面板"""
        changed = False
        
        with st.expander("🔧 列操作"):
            current_data = st.session_state.ai_table_data
            
            if current_data.empty:
                st.warning("没有列可供操作")
                return False
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**删除列**")
                col_to_delete = st.selectbox(
                    "选择要删除的列",
                    options=current_data.columns.tolist(),
                    key="delete_column_select"
                )
                
                if st.button("🗑️ 删除选中列", key="delete_column_btn"):
                    st.session_state.ai_table_data = self.data_handler.remove_column(
                        current_data, col_to_delete
                    )
                    # 同时删除列配置
                    if col_to_delete in st.session_state.ai_table_column_configs:
                        del st.session_state.ai_table_column_configs[col_to_delete]
                    changed = True
                    st.success(f"✅ 已删除列: {col_to_delete}")
            
            with col2:
                st.write("**重命名列**")
                col_to_rename = st.selectbox(
                    "选择要重命名的列",
                    options=current_data.columns.tolist(),
                    key="rename_column_select"
                )
                
                new_col_name = st.text_input(
                    "新列名",
                    key="rename_column_input"
                )
                
                if st.button("✏️ 重命名", key="rename_column_btn"):
                    if new_col_name.strip():
                        st.session_state.ai_table_data = self.data_handler.rename_column(
                            current_data, col_to_rename, new_col_name
                        )
                        # 更新列配置
                        if col_to_rename in st.session_state.ai_table_column_configs:
                            config = st.session_state.ai_table_column_configs[col_to_rename]
                            config.name = new_col_name
                            st.session_state.ai_table_column_configs[new_col_name] = config
                            del st.session_state.ai_table_column_configs[col_to_rename]
                        changed = True
                        st.success(f"✅ 列已重命名: {col_to_rename} → {new_col_name}")
            
            # 列重排序
            st.write("**列顺序调整**")
            if len(current_data.columns) > 1:
                new_order = sort_items(
                    current_data.columns.tolist(),
                    direction="horizontal",
                    key="column_reorder"
                )
                
                if new_order and new_order != current_data.columns.tolist():
                    st.session_state.ai_table_data = self.data_handler.reorder_columns(
                        current_data, new_order
                    )
                    changed = True
                    st.success("✅ 列顺序已更新")
        
        return changed
    
    def render_data_summary(self, data: pd.DataFrame):
        """渲染数据摘要"""
        with st.expander("📈 数据摘要"):
            if data.empty:
                st.info("暂无数据")
                return
            
            summary = self.data_handler.get_data_summary(data)
            
            # 基本信息
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("总行数", summary["rows"])
            with col2:
                st.metric("总列数", summary["columns"])
            with col3:
                st.metric("内存使用", f"{summary['memory_usage'] / 1024:.1f} KB")
            with col4:
                null_percent = sum(summary["null_counts"].values()) / (summary["rows"] * summary["columns"]) * 100
                st.metric("空值率", f"{null_percent:.1f}%")
            
            # 列统计信息
            st.write("**列统计信息:**")
            for col, stats in summary["column_stats"].items():
                with st.expander(f"📋 {col}"):
                    col_info1, col_info2 = st.columns(2)
                    
                    with col_info1:
                        st.write(f"**类型**: {stats['type']}")
                        st.write(f"**空值数**: {stats['null_count']}")
                        st.write(f"**唯一值数**: {stats['unique_count']}")
                    
                    with col_info2:
                        if 'mean' in stats:
                            st.write(f"**平均值**: {stats['mean']:.2f}")
                            st.write(f"**最小值**: {stats['min']}")
                            st.write(f"**最大值**: {stats['max']}")
                        elif 'most_common' in stats:
                            st.write(f"**最常见值**: {stats['most_common']}")
                            st.write(f"**平均长度**: {stats['avg_length']:.1f}")
    
    def render(self) -> pd.DataFrame:
        """渲染完整的表格界面"""
        st.title("🤖 AI智能表格系统")
        
        # 工具栏
        toolbar_changed = self.render_toolbar()
        
        # 添加列对话框
        if st.session_state.get('show_add_column', False):
            add_col_changed = self.render_add_column_dialog()
            if add_col_changed:
                st.rerun()
        
        # 获取当前数据
        current_data = st.session_state.ai_table_data.copy()
        
        # 搜索和筛选
        if st.session_state.get('show_search', False):
            current_data = self.render_search_panel()
        
        # 分组处理
        if st.session_state.get('show_grouping', False):
            current_data = self.render_grouping_panel(current_data)
        
        # 排序处理
        current_data = self.render_sorting_panel(current_data)
        
        # 树结构处理
        current_data = self.render_tree_panel(current_data)
        
        # 格式化面板
        if st.session_state.get('show_formatting', False):
            with st.expander("🎨 数据格式化", expanded=True):
                self.formatter.render_formatter_ui(current_data, "main_formatter")
        
        # 主表格编辑器
        st.markdown("### 📊 数据表格")
        final_data = self.render_data_editor(current_data)
        
        # 列操作面板
        col_changed = self.render_column_operations()
        if col_changed:
            st.rerun()
        
        # 数据摘要
        self.render_data_summary(final_data)
        
        # 导出功能
        self.export_manager.render_export_ui(
            final_data,
            column_configs=st.session_state.ai_table_column_configs,
            filters=self.filter.export_filters(),
            formatters=self.formatter.export_formatters(),
            key_prefix="main_export"
        )
        
        return final_data
    
    def get_table_state(self) -> Dict[str, Any]:
        """获取表格状态"""
        return {
            "data": st.session_state.ai_table_data.to_dict(),
            "column_configs": {
                name: {
                    "name": config.name,
                    "type": config.type.value,
                    "width": config.width,
                    "options": config.options,
                    "min_value": config.min_value,
                    "max_value": config.max_value,
                    "step": config.step,
                    "format": config.format,
                    "required": config.required,
                    "default_value": config.default_value,
                    "help_text": config.help_text
                }
                for name, config in st.session_state.ai_table_column_configs.items()
            },
            "filters": self.filter.export_filters(),
            "formatters": self.formatter.export_formatters(),
            "tree_mode": self.tree_mode,
            "tree_parent_col": self.tree_parent_col,
            "tree_child_col": self.tree_child_col
        }
    
    def load_table_state(self, state: Dict[str, Any]):
        """加载表格状态"""
        # 加载数据
        if "data" in state:
            self.data = pd.DataFrame(state["data"])
            st.session_state.ai_table_data = self.data.copy()
        
        # 加载列配置
        if "column_configs" in state:
            configs = {}
            for name, config_dict in state["column_configs"].items():
                config = ColumnConfig(
                    name=config_dict["name"],
                    type=ColumnType(config_dict["type"]),
                    width=config_dict.get("width"),
                    options=config_dict.get("options"),
                    min_value=config_dict.get("min_value"),
                    max_value=config_dict.get("max_value"),
                    step=config_dict.get("step"),
                    format=config_dict.get("format"),
                    required=config_dict.get("required", False),
                    default_value=config_dict.get("default_value"),
                    help_text=config_dict.get("help_text")
                )
                configs[name] = config
            
            self.column_configs = configs
            st.session_state.ai_table_column_configs = configs
        
        # 加载筛选器
        if "filters" in state:
            self.filter.import_filters(state["filters"])
        
        # 加载格式化器
        if "formatters" in state:
            self.formatter.import_formatters(state["formatters"])
        
        # 加载树结构设置
        self.tree_mode = state.get("tree_mode", False)
        self.tree_parent_col = state.get("tree_parent_col")
        self.tree_child_col = state.get("tree_child_col") 