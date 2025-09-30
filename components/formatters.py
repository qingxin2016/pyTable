"""
表格格式化器
支持条件格式化、颜色填充和样式设置
"""

from typing import Dict, List, Any, Optional, Callable
import pandas as pd
import streamlit as st
from dataclasses import dataclass
from enum import Enum
import plotly.express as px
import numpy as np


class FormatType(Enum):
    """格式化类型"""
    BACKGROUND_COLOR = "背景色"
    TEXT_COLOR = "文字色"
    FONT_WEIGHT = "字体粗细"
    FONT_SIZE = "字体大小"
    BORDER = "边框"
    PROGRESS_BAR = "进度条"
    DATA_BARS = "数据条"
    COLOR_SCALE = "色阶"
    ICON_SET = "图标集"


class ConditionType(Enum):
    """条件类型"""
    VALUE = "值"
    CELL_VALUE = "单元格值"
    FORMULA = "公式"
    TOP_BOTTOM = "前/后N项"
    ABOVE_BELOW_AVERAGE = "高于/低于平均值"
    DUPLICATE = "重复值"
    UNIQUE = "唯一值"
    BLANK = "空白"
    ERROR = "错误"


@dataclass
class FormatCondition:
    """格式化条件"""
    column: str
    condition_type: ConditionType
    operator: str  # ==, !=, >, <, >=, <=, between, contains
    value: Any = None
    value2: Any = None
    format_type: FormatType = FormatType.BACKGROUND_COLOR
    format_value: str = "#FFFF00"  # 默认黄色
    
    def check_condition(self, row_value: Any, row_data: pd.Series = None) -> bool:
        """检查条件是否满足"""
        if self.condition_type == ConditionType.BLANK:
            return pd.isna(row_value) or str(row_value).strip() == ""
        
        if self.condition_type == ConditionType.DUPLICATE:
            # 需要整个数据集来判断重复
            return False  # 在应用时单独处理
        
        if self.condition_type == ConditionType.UNIQUE:
            # 需要整个数据集来判断唯一
            return False  # 在应用时单独处理
        
        if self.condition_type == ConditionType.VALUE:
            if self.operator == "==":
                return row_value == self.value
            elif self.operator == "!=":
                return row_value != self.value
            elif self.operator == ">":
                try:
                    return float(row_value) > float(self.value)
                except:
                    return False
            elif self.operator == "<":
                try:
                    return float(row_value) < float(self.value)
                except:
                    return False
            elif self.operator == ">=":
                try:
                    return float(row_value) >= float(self.value)
                except:
                    return False
            elif self.operator == "<=":
                try:
                    return float(row_value) <= float(self.value)
                except:
                    return False
            elif self.operator == "between":
                try:
                    val = float(row_value)
                    return float(self.value) <= val <= float(self.value2)
                except:
                    return False
            elif self.operator == "contains":
                return str(self.value).lower() in str(row_value).lower()
        
        return False


class TableFormatter:
    """表格格式化器"""
    
    def __init__(self):
        self.conditions: List[FormatCondition] = []
        self.global_styles: Dict[str, Any] = {}
        
    def add_condition(self, condition: FormatCondition):
        """添加格式化条件"""
        self.conditions.append(condition)
        
    def remove_condition(self, index: int):
        """移除格式化条件"""
        if 0 <= index < len(self.conditions):
            self.conditions.pop(index)
            
    def clear_conditions(self):
        """清空所有格式化条件"""
        self.conditions.clear()
        
    def apply_formatting(self, df: pd.DataFrame) -> pd.DataFrame:
        """应用格式化到DataFrame"""
        if df.empty:
            return df
        
        # 创建样式DataFrame
        styled_df = df.copy()
        
        # 应用条件格式化
        for condition in self.conditions:
            if condition.column not in df.columns:
                continue
                
            # 处理特殊条件类型
            if condition.condition_type == ConditionType.DUPLICATE:
                duplicated_mask = df[condition.column].duplicated(keep=False)
                self._apply_style_to_column(styled_df, condition.column, duplicated_mask, condition)
            elif condition.condition_type == ConditionType.UNIQUE:
                unique_mask = ~df[condition.column].duplicated(keep=False)
                self._apply_style_to_column(styled_df, condition.column, unique_mask, condition)
            elif condition.condition_type == ConditionType.ABOVE_BELOW_AVERAGE:
                if df[condition.column].dtype in ['int64', 'float64']:
                    mean_val = df[condition.column].mean()
                    if condition.operator == "above":
                        mask = df[condition.column] > mean_val
                    else:
                        mask = df[condition.column] < mean_val
                    self._apply_style_to_column(styled_df, condition.column, mask, condition)
            else:
                # 普通条件
                mask = df[condition.column].apply(
                    lambda x: condition.check_condition(x)
                )
                self._apply_style_to_column(styled_df, condition.column, mask, condition)
        
        return styled_df
    
    def _apply_style_to_column(self, df: pd.DataFrame, column: str, mask: pd.Series, condition: FormatCondition):
        """应用样式到指定列"""
        # 这里可以根据需要扩展样式应用逻辑
        # 由于Streamlit的限制，我们主要用于数据标记而不是实际样式
        pass
    
    def get_color_scale_style(self, df: pd.DataFrame, column: str, colorscale: str = "Blues") -> Dict[int, str]:
        """获取色阶样式"""
        if column not in df.columns or df[column].dtype not in ['int64', 'float64']:
            return {}
        
        values = df[column].dropna()
        if values.empty:
            return {}
        
        # 标准化值到0-1范围
        min_val, max_val = values.min(), values.max()
        if min_val == max_val:
            return {}
        
        colors = {}
        for idx, val in enumerate(df[column]):
            if pd.notna(val):
                # 计算颜色强度
                intensity = (val - min_val) / (max_val - min_val)
                # 使用plotly色板
                color = px.colors.sample_colorscale(colorscale, intensity)[0]
                colors[idx] = color
        
        return colors
    
    def render_formatter_ui(self, df: pd.DataFrame, key_prefix: str = "format") -> bool:
        """渲染格式化器UI"""
        changed = False
        
        st.subheader("🎨 数据格式化")
        
        # 显示现有条件
        for i, condition in enumerate(self.conditions):
            with st.expander(f"格式化规则 {i+1}: {condition.column}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**列**: {condition.column}")
                    st.write(f"**条件**: {condition.condition_type.value}")
                    st.write(f"**操作**: {condition.operator}")
                    st.write(f"**值**: {condition.value}")
                    st.write(f"**格式**: {condition.format_type.value}")
                    if condition.format_type in [FormatType.BACKGROUND_COLOR, FormatType.TEXT_COLOR]:
                        st.color_picker("颜色预览", value=condition.format_value, disabled=True)
                
                with col2:
                    if st.button("删除", key=f"{key_prefix}_remove_{i}"):
                        self.remove_condition(i)
                        changed = True
                        st.rerun()
        
        # 添加新格式化条件
        with st.expander("➕ 添加格式化规则"):
            if df.empty:
                st.warning("没有数据可供格式化")
                return changed
            
            col1, col2 = st.columns(2)
            
            with col1:
                column = st.selectbox(
                    "选择列",
                    options=df.columns.tolist(),
                    key=f"{key_prefix}_new_column"
                )
                
                condition_type = st.selectbox(
                    "条件类型",
                    options=[ct.value for ct in ConditionType],
                    key=f"{key_prefix}_new_condition_type"
                )
            
            with col2:
                format_type = st.selectbox(
                    "格式类型",
                    options=[ft.value for ft in FormatType],
                    key=f"{key_prefix}_new_format_type"
                )
            
            # 根据条件类型显示操作符和值
            condition_type_enum = ConditionType(condition_type)
            operator = "=="
            value = None
            value2 = None
            
            if condition_type_enum == ConditionType.VALUE:
                operator = st.selectbox(
                    "操作符",
                    options=["==", "!=", ">", "<", ">=", "<=", "between", "contains"],
                    key=f"{key_prefix}_new_operator"
                )
                
                if operator == "between":
                    col_val1, col_val2 = st.columns(2)
                    with col_val1:
                        value = st.text_input("最小值", key=f"{key_prefix}_new_value")
                    with col_val2:
                        value2 = st.text_input("最大值", key=f"{key_prefix}_new_value2")
                else:
                    if pd.api.types.is_numeric_dtype(df[column]):
                        value = st.number_input("值", key=f"{key_prefix}_new_value")
                    else:
                        value = st.text_input("值", key=f"{key_prefix}_new_value")
            elif condition_type_enum == ConditionType.ABOVE_BELOW_AVERAGE:
                operator = st.selectbox(
                    "类型",
                    options=["above", "below"],
                    key=f"{key_prefix}_new_avg_type"
                )
            
            # 格式值设置
            format_type_enum = FormatType(format_type)
            format_value = "#FFFF00"
            
            if format_type_enum in [FormatType.BACKGROUND_COLOR, FormatType.TEXT_COLOR]:
                format_value = st.color_picker(
                    "选择颜色",
                    value="#FFFF00",
                    key=f"{key_prefix}_new_format_value"
                )
            elif format_type_enum == FormatType.FONT_WEIGHT:
                format_value = st.selectbox(
                    "字体粗细",
                    options=["normal", "bold", "lighter"],
                    key=f"{key_prefix}_new_font_weight"
                )
            elif format_type_enum == FormatType.FONT_SIZE:
                format_value = st.slider(
                    "字体大小",
                    min_value=8,
                    max_value=24,
                    value=12,
                    key=f"{key_prefix}_new_font_size"
                )
            
            if st.button("添加格式化规则", key=f"{key_prefix}_add"):
                condition = FormatCondition(
                    column=column,
                    condition_type=condition_type_enum,
                    operator=operator,
                    value=value,
                    value2=value2,
                    format_type=format_type_enum,
                    format_value=format_value
                )
                self.add_condition(condition)
                changed = True
                st.rerun()
        
        # 快速格式化选项
        with st.expander("⚡ 快速格式化"):
            st.write("**数值列色阶**")
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            
            if numeric_columns:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    color_column = st.selectbox(
                        "选择数值列",
                        options=numeric_columns,
                        key=f"{key_prefix}_color_column"
                    )
                
                with col2:
                    colorscale = st.selectbox(
                        "色阶",
                        options=["Blues", "Reds", "Greens", "Viridis", "Plasma"],
                        key=f"{key_prefix}_colorscale"
                    )
                
                with col3:
                    if st.button("应用色阶", key=f"{key_prefix}_apply_colorscale"):
                        # 创建色阶格式化条件
                        condition = FormatCondition(
                            column=color_column,
                            condition_type=ConditionType.VALUE,
                            operator=">=",
                            value=df[color_column].min(),
                            format_type=FormatType.COLOR_SCALE,
                            format_value=colorscale
                        )
                        self.add_condition(condition)
                        changed = True
                        st.rerun()
        
        # 清空所有条件
        if self.conditions and st.button("🗑️ 清空所有格式化规则", key=f"{key_prefix}_clear"):
            self.clear_conditions()
            changed = True
            st.rerun()
        
        return changed
    
    def get_conditional_styles(self, df: pd.DataFrame) -> Dict[str, Dict[int, str]]:
        """获取条件样式字典"""
        styles = {}
        
        for condition in self.conditions:
            if condition.column not in df.columns:
                continue
            
            column_styles = {}
            
            if condition.format_type == FormatType.COLOR_SCALE:
                column_styles = self.get_color_scale_style(df, condition.column, condition.format_value)
            else:
                # 其他条件格式化
                for idx, row in df.iterrows():
                    value = row[condition.column]
                    if condition.check_condition(value, row):
                        if condition.format_type in [FormatType.BACKGROUND_COLOR, FormatType.TEXT_COLOR]:
                            column_styles[idx] = condition.format_value
            
            if column_styles:
                styles[condition.column] = column_styles
        
        return styles
    
    def export_formatters(self) -> Dict[str, Any]:
        """导出格式化规则"""
        return {
            "conditions": [
                {
                    "column": c.column,
                    "condition_type": c.condition_type.value,
                    "operator": c.operator,
                    "value": c.value,
                    "value2": c.value2,
                    "format_type": c.format_type.value,
                    "format_value": c.format_value
                }
                for c in self.conditions
            ],
            "global_styles": self.global_styles
        }
    
    def import_formatters(self, format_data: Dict[str, Any]):
        """导入格式化规则"""
        self.conditions.clear()
        self.global_styles = format_data.get("global_styles", {})
        
        for cond_data in format_data.get("conditions", []):
            condition = FormatCondition(
                column=cond_data["column"],
                condition_type=ConditionType(cond_data["condition_type"]),
                operator=cond_data["operator"],
                value=cond_data.get("value"),
                value2=cond_data.get("value2"),
                format_type=FormatType(cond_data["format_type"]),
                format_value=cond_data["format_value"]
            )
            self.conditions.append(condition) 