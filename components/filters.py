"""
表格筛选器
支持多种筛选条件和组合筛选
"""

from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import streamlit as st
from dataclasses import dataclass
from enum import Enum
import re
from datetime import datetime, date


class FilterOperator(Enum):
    """筛选操作符"""
    EQUALS = "等于"
    NOT_EQUALS = "不等于"
    CONTAINS = "包含"
    NOT_CONTAINS = "不包含"
    STARTS_WITH = "开始于"
    ENDS_WITH = "结束于"
    GREATER_THAN = "大于"
    GREATER_EQUAL = "大于等于"
    LESS_THAN = "小于"
    LESS_EQUAL = "小于等于"
    BETWEEN = "介于"
    IN = "在列表中"
    NOT_IN = "不在列表中"
    IS_EMPTY = "为空"
    IS_NOT_EMPTY = "不为空"
    REGEX = "正则表达式"


@dataclass
class FilterCondition:
    """筛选条件"""
    column: str
    operator: FilterOperator
    value: Any = None
    value2: Any = None  # 用于BETWEEN操作
    case_sensitive: bool = False
    
    def apply(self, df: pd.DataFrame) -> pd.Series:
        """应用筛选条件到DataFrame"""
        if self.column not in df.columns:
            return pd.Series([True] * len(df))
        
        col_data = df[self.column]
        
        if self.operator == FilterOperator.EQUALS:
            return col_data == self.value
        elif self.operator == FilterOperator.NOT_EQUALS:
            return col_data != self.value
        elif self.operator == FilterOperator.CONTAINS:
            if self.case_sensitive:
                return col_data.astype(str).str.contains(str(self.value), na=False)
            else:
                return col_data.astype(str).str.contains(str(self.value), case=False, na=False)
        elif self.operator == FilterOperator.NOT_CONTAINS:
            if self.case_sensitive:
                return ~col_data.astype(str).str.contains(str(self.value), na=False)
            else:
                return ~col_data.astype(str).str.contains(str(self.value), case=False, na=False)
        elif self.operator == FilterOperator.STARTS_WITH:
            if self.case_sensitive:
                return col_data.astype(str).str.startswith(str(self.value), na=False)
            else:
                return col_data.astype(str).str.lower().str.startswith(str(self.value).lower(), na=False)
        elif self.operator == FilterOperator.ENDS_WITH:
            if self.case_sensitive:
                return col_data.astype(str).str.endswith(str(self.value), na=False)
            else:
                return col_data.astype(str).str.lower().str.endswith(str(self.value).lower(), na=False)
        elif self.operator == FilterOperator.GREATER_THAN:
            return pd.to_numeric(col_data, errors='coerce') > self.value
        elif self.operator == FilterOperator.GREATER_EQUAL:
            return pd.to_numeric(col_data, errors='coerce') >= self.value
        elif self.operator == FilterOperator.LESS_THAN:
            return pd.to_numeric(col_data, errors='coerce') < self.value
        elif self.operator == FilterOperator.LESS_EQUAL:
            return pd.to_numeric(col_data, errors='coerce') <= self.value
        elif self.operator == FilterOperator.BETWEEN:
            numeric_data = pd.to_numeric(col_data, errors='coerce')
            return (numeric_data >= self.value) & (numeric_data <= self.value2)
        elif self.operator == FilterOperator.IN:
            return col_data.isin(self.value if isinstance(self.value, list) else [self.value])
        elif self.operator == FilterOperator.NOT_IN:
            return ~col_data.isin(self.value if isinstance(self.value, list) else [self.value])
        elif self.operator == FilterOperator.IS_EMPTY:
            return col_data.isna() | (col_data.astype(str) == "")
        elif self.operator == FilterOperator.IS_NOT_EMPTY:
            return col_data.notna() & (col_data.astype(str) != "")
        elif self.operator == FilterOperator.REGEX:
            try:
                flags = 0 if self.case_sensitive else re.IGNORECASE
                return col_data.astype(str).str.contains(str(self.value), regex=True, flags=flags, na=False)
            except re.error:
                return pd.Series([False] * len(df))
        
        return pd.Series([True] * len(df))


class TableFilter:
    """表格筛选器"""
    
    def __init__(self):
        self.conditions: List[FilterCondition] = []
        self.logic_operator = "AND"  # AND 或 OR
        
    def add_condition(self, condition: FilterCondition):
        """添加筛选条件"""
        self.conditions.append(condition)
        
    def remove_condition(self, index: int):
        """移除筛选条件"""
        if 0 <= index < len(self.conditions):
            self.conditions.pop(index)
            
    def clear_conditions(self):
        """清空所有筛选条件"""
        self.conditions.clear()
        
    def apply_filters(self, df: pd.DataFrame) -> pd.DataFrame:
        """应用所有筛选条件"""
        if not self.conditions:
            return df
            
        # 应用第一个条件
        result_mask = self.conditions[0].apply(df)
        
        # 应用其余条件
        for condition in self.conditions[1:]:
            condition_mask = condition.apply(df)
            if self.logic_operator == "AND":
                result_mask = result_mask & condition_mask
            else:  # OR
                result_mask = result_mask | condition_mask
                
        return df[result_mask]
    
    def render_filter_ui(self, df: pd.DataFrame, key_prefix: str = "filter") -> bool:
        """渲染筛选器UI"""
        changed = False
        
        st.subheader("🔍 数据筛选")
        
        # 逻辑操作符选择
        new_logic = st.selectbox(
            "条件组合方式",
            options=["AND", "OR"],
            index=0 if self.logic_operator == "AND" else 1,
            key=f"{key_prefix}_logic"
        )
        if new_logic != self.logic_operator:
            self.logic_operator = new_logic
            changed = True
        
        # 显示现有条件
        for i, condition in enumerate(self.conditions):
            with st.expander(f"筛选条件 {i+1}: {condition.column} {condition.operator.value}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**列**: {condition.column}")
                    st.write(f"**操作**: {condition.operator.value}")
                    st.write(f"**值**: {condition.value}")
                    if condition.value2 is not None:
                        st.write(f"**值2**: {condition.value2}")
                
                with col2:
                    if st.button("删除", key=f"{key_prefix}_remove_{i}"):
                        self.remove_condition(i)
                        changed = True
                        st.rerun()
        
        # 添加新条件
        with st.expander("➕ 添加筛选条件"):
            if df.empty:
                st.warning("没有数据可供筛选")
                return changed
                
            col1, col2 = st.columns(2)
            
            with col1:
                column = st.selectbox(
                    "选择列",
                    options=df.columns.tolist(),
                    key=f"{key_prefix}_new_column"
                )
                
            with col2:
                operator = st.selectbox(
                    "操作符",
                    options=[op.value for op in FilterOperator],
                    key=f"{key_prefix}_new_operator"
                )
                
            # 根据操作符显示值输入
            operator_enum = FilterOperator(operator)
            
            value = None
            value2 = None
            
            if operator_enum not in [FilterOperator.IS_EMPTY, FilterOperator.IS_NOT_EMPTY]:
                if operator_enum == FilterOperator.BETWEEN:
                    col_val1, col_val2 = st.columns(2)
                    with col_val1:
                        value = st.text_input("最小值", key=f"{key_prefix}_new_value")
                    with col_val2:
                        value2 = st.text_input("最大值", key=f"{key_prefix}_new_value2")
                elif operator_enum in [FilterOperator.IN, FilterOperator.NOT_IN]:
                    value_text = st.text_area("值列表（每行一个）", key=f"{key_prefix}_new_value")
                    value = [v.strip() for v in value_text.split('\n') if v.strip()]
                else:
                    # 根据列的数据类型推断输入类型
                    sample_value = df[column].dropna().iloc[0] if not df[column].dropna().empty else ""
                    
                    if pd.api.types.is_numeric_dtype(df[column]):
                        value = st.number_input("值", key=f"{key_prefix}_new_value")
                    elif pd.api.types.is_datetime64_any_dtype(df[column]):
                        value = st.date_input("值", key=f"{key_prefix}_new_value")
                    else:
                        value = st.text_input("值", key=f"{key_prefix}_new_value")
            
            # 大小写敏感选项
            case_sensitive = False
            if operator_enum in [FilterOperator.CONTAINS, FilterOperator.NOT_CONTAINS, 
                               FilterOperator.STARTS_WITH, FilterOperator.ENDS_WITH, 
                               FilterOperator.REGEX]:
                case_sensitive = st.checkbox("区分大小写", key=f"{key_prefix}_case_sensitive")
            
            if st.button("添加条件", key=f"{key_prefix}_add"):
                # 转换值类型
                try:
                    if pd.api.types.is_numeric_dtype(df[column]) and value is not None and value != "":
                        value = pd.to_numeric(value)
                        if value2 is not None and value2 != "":
                            value2 = pd.to_numeric(value2)
                except:
                    pass
                
                condition = FilterCondition(
                    column=column,
                    operator=operator_enum,
                    value=value,
                    value2=value2,
                    case_sensitive=case_sensitive
                )
                self.add_condition(condition)
                changed = True
                st.rerun()
        
        # 清空所有条件
        if self.conditions and st.button("🗑️ 清空所有筛选条件", key=f"{key_prefix}_clear"):
            self.clear_conditions()
            changed = True
            st.rerun()
        
        return changed
    
    def get_filter_summary(self) -> str:
        """获取筛选条件摘要"""
        if not self.conditions:
            return "无筛选条件"
        
        summary_parts = []
        for condition in self.conditions:
            part = f"{condition.column} {condition.operator.value}"
            if condition.value is not None:
                part += f" {condition.value}"
            if condition.value2 is not None:
                part += f" 到 {condition.value2}"
            summary_parts.append(part)
        
        return f" {self.logic_operator} ".join(summary_parts)
    
    def export_filters(self) -> Dict[str, Any]:
        """导出筛选条件"""
        return {
            "logic_operator": self.logic_operator,
            "conditions": [
                {
                    "column": c.column,
                    "operator": c.operator.value,
                    "value": c.value,
                    "value2": c.value2,
                    "case_sensitive": c.case_sensitive
                }
                for c in self.conditions
            ]
        }
    
    def import_filters(self, filter_data: Dict[str, Any]):
        """导入筛选条件"""
        self.logic_operator = filter_data.get("logic_operator", "AND")
        self.conditions.clear()
        
        for cond_data in filter_data.get("conditions", []):
            condition = FilterCondition(
                column=cond_data["column"],
                operator=FilterOperator(cond_data["operator"]),
                value=cond_data.get("value"),
                value2=cond_data.get("value2"),
                case_sensitive=cond_data.get("case_sensitive", False)
            )
            self.conditions.append(condition) 