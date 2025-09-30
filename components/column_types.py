"""
列类型定义和配置
支持多种数据类型的列配置
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Any, Optional, Dict
import streamlit as st
import pandas as pd
from datetime import datetime, date


class ColumnType(Enum):
    """列类型枚举"""
    TEXT = "text"
    NUMBER = "number"
    INTEGER = "integer"
    FLOAT = "float"
    SELECT = "select"
    MULTISELECT = "multiselect"
    DATE = "date"
    DATETIME = "datetime"
    TIME = "time"
    BOOLEAN = "boolean"
    URL = "url"
    EMAIL = "email"
    PHONE = "phone"
    COLOR = "color"
    RATING = "rating"
    PROGRESS = "progress"


@dataclass
class ColumnConfig:
    """列配置类"""
    name: str
    type: ColumnType
    width: Optional[int] = None
    options: Optional[List[str]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    step: Optional[float] = None
    format: Optional[str] = None
    required: bool = False
    default_value: Any = None
    help_text: Optional[str] = None
    
    def __post_init__(self):
        """初始化后处理"""
        if self.type in [ColumnType.SELECT, ColumnType.MULTISELECT] and not self.options:
            self.options = []
        
        if self.type == ColumnType.NUMBER and not self.step:
            self.step = 1.0
        
        if self.type == ColumnType.INTEGER and not self.step:
            self.step = 1
            
    def get_input_widget(self, key: str, value: Any = None) -> Any:
        """根据列类型获取对应的输入组件"""
        if value is None:
            value = self.default_value
            
        if self.type == ColumnType.TEXT:
            return st.text_input(
                self.name, 
                value=str(value) if value is not None else "",
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.NUMBER:
            return st.number_input(
                self.name,
                value=float(value) if value is not None else 0.0,
                min_value=self.min_value,
                max_value=self.max_value,
                step=self.step,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.INTEGER:
            return st.number_input(
                self.name,
                value=int(value) if value is not None else 0,
                min_value=int(self.min_value) if self.min_value else None,
                max_value=int(self.max_value) if self.max_value else None,
                step=int(self.step),
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.SELECT:
            return st.selectbox(
                self.name,
                options=self.options,
                index=self.options.index(value) if value in self.options else 0,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.MULTISELECT:
            default = value if isinstance(value, list) else [value] if value else []
            return st.multiselect(
                self.name,
                options=self.options,
                default=default,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.DATE:
            if isinstance(value, str):
                try:
                    value = pd.to_datetime(value).date()
                except:
                    value = date.today()
            elif value is None:
                value = date.today()
            return st.date_input(
                self.name,
                value=value,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.DATETIME:
            if isinstance(value, str):
                try:
                    value = pd.to_datetime(value)
                except:
                    value = datetime.now()
            elif value is None:
                value = datetime.now()
            return st.datetime_input(
                self.name,
                value=value,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.TIME:
            if isinstance(value, str):
                try:
                    value = pd.to_datetime(value).time()
                except:
                    value = datetime.now().time()
            elif value is None:
                value = datetime.now().time()
            return st.time_input(
                self.name,
                value=value,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.BOOLEAN:
            return st.checkbox(
                self.name,
                value=bool(value) if value is not None else False,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.COLOR:
            return st.color_picker(
                self.name,
                value=str(value) if value else "#000000",
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.RATING:
            return st.slider(
                self.name,
                min_value=int(self.min_value or 1),
                max_value=int(self.max_value or 5),
                value=int(value) if value is not None else 1,
                step=1,
                key=key,
                help=self.help_text
            )
            
        elif self.type == ColumnType.PROGRESS:
            return st.slider(
                self.name,
                min_value=0,
                max_value=100,
                value=int(value) if value is not None else 0,
                step=1,
                format="%d%%",
                key=key,
                help=self.help_text
            )
            
        else:
            return st.text_input(
                self.name,
                value=str(value) if value is not None else "",
                key=key,
                help=self.help_text
            )
    
    def validate_value(self, value: Any) -> tuple[bool, str]:
        """验证值是否符合列类型要求"""
        if self.required and (value is None or value == ""):
            return False, f"{self.name} 是必填字段"
            
        if value is None or value == "":
            return True, ""
            
        try:
            if self.type == ColumnType.NUMBER:
                val = float(value)
                if self.min_value is not None and val < self.min_value:
                    return False, f"{self.name} 不能小于 {self.min_value}"
                if self.max_value is not None and val > self.max_value:
                    return False, f"{self.name} 不能大于 {self.max_value}"
                    
            elif self.type == ColumnType.INTEGER:
                val = int(value)
                if self.min_value is not None and val < self.min_value:
                    return False, f"{self.name} 不能小于 {self.min_value}"
                if self.max_value is not None and val > self.max_value:
                    return False, f"{self.name} 不能大于 {self.max_value}"
                    
            elif self.type in [ColumnType.SELECT, ColumnType.MULTISELECT]:
                if self.options and value not in self.options:
                    return False, f"{self.name} 必须选择有效选项"
                    
        except (ValueError, TypeError):
            return False, f"{self.name} 类型不正确"
            
        return True, ""
    
    def format_value(self, value: Any) -> str:
        """格式化显示值"""
        if value is None or value == "":
            return ""
            
        if self.type == ColumnType.NUMBER and self.format:
            return self.format.format(value)
        elif self.type == ColumnType.DATE:
            if isinstance(value, str):
                value = pd.to_datetime(value).date()
            return value.strftime("%Y-%m-%d")
        elif self.type == ColumnType.DATETIME:
            if isinstance(value, str):
                value = pd.to_datetime(value)
            return value.strftime("%Y-%m-%d %H:%M:%S")
        elif self.type == ColumnType.TIME:
            if isinstance(value, str):
                value = pd.to_datetime(value).time()
            return value.strftime("%H:%M:%S")
        elif self.type == ColumnType.PROGRESS:
            return f"{value}%"
        elif self.type == ColumnType.MULTISELECT:
            return ", ".join(value) if isinstance(value, list) else str(value)
        else:
            return str(value) 