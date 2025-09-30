"""
数据处理工具
提供数据操作、验证和转换功能
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, date
import json
import re


class DataHandler:
    """数据处理器"""
    
    @staticmethod
    def create_empty_dataframe(columns: List[str] = None) -> pd.DataFrame:
        """创建空的DataFrame"""
        if columns is None:
            columns = ["列1", "列2", "列3"]
        return pd.DataFrame(columns=columns)
    
    @staticmethod
    def add_row(df: pd.DataFrame, data: Dict[str, Any] = None) -> pd.DataFrame:
        """添加新行"""
        if data is None:
            # 创建空行
            data = {col: "" for col in df.columns}
        
        # 确保所有列都存在
        for col in df.columns:
            if col not in data:
                data[col] = ""
        
        # 使用concat替代append
        new_row = pd.DataFrame([data])
        return pd.concat([df, new_row], ignore_index=True)
    
    @staticmethod
    def add_column(df: pd.DataFrame, column_name: str, default_value: Any = "", position: int = None) -> pd.DataFrame:
        """添加新列"""
        if column_name in df.columns:
            # 如果列已存在，生成唯一名称
            counter = 1
            original_name = column_name
            while column_name in df.columns:
                column_name = f"{original_name}_{counter}"
                counter += 1
        
        new_df = df.copy()
        
        if position is None or position >= len(df.columns):
            # 添加到末尾
            new_df[column_name] = default_value
        else:
            # 插入到指定位置
            columns = new_df.columns.tolist()
            columns.insert(position, column_name)
            new_df[column_name] = default_value
            new_df = new_df[columns]
        
        return new_df
    
    @staticmethod
    def remove_row(df: pd.DataFrame, index: int) -> pd.DataFrame:
        """删除行"""
        if 0 <= index < len(df):
            return df.drop(df.index[index]).reset_index(drop=True)
        return df
    
    @staticmethod
    def remove_column(df: pd.DataFrame, column_name: str) -> pd.DataFrame:
        """删除列"""
        if column_name in df.columns:
            return df.drop(columns=[column_name])
        return df
    
    @staticmethod
    def rename_column(df: pd.DataFrame, old_name: str, new_name: str) -> pd.DataFrame:
        """重命名列"""
        if old_name in df.columns and new_name not in df.columns:
            return df.rename(columns={old_name: new_name})
        return df
    
    @staticmethod
    def reorder_columns(df: pd.DataFrame, new_order: List[str]) -> pd.DataFrame:
        """重新排序列"""
        # 确保所有列都存在
        valid_columns = [col for col in new_order if col in df.columns]
        remaining_columns = [col for col in df.columns if col not in valid_columns]
        final_order = valid_columns + remaining_columns
        return df[final_order]
    
    @staticmethod
    def move_row(df: pd.DataFrame, from_index: int, to_index: int) -> pd.DataFrame:
        """移动行位置"""
        if not (0 <= from_index < len(df) and 0 <= to_index < len(df)):
            return df
        
        # 获取要移动的行
        row_data = df.iloc[from_index].copy()
        
        # 删除原行
        df_new = df.drop(df.index[from_index]).reset_index(drop=True)
        
        # 插入到新位置
        if to_index >= len(df_new):
            # 插入到末尾
            df_new = pd.concat([df_new, pd.DataFrame([row_data])], ignore_index=True)
        else:
            # 插入到指定位置
            before = df_new.iloc[:to_index]
            after = df_new.iloc[to_index:]
            df_new = pd.concat([before, pd.DataFrame([row_data]), after], ignore_index=True)
        
        return df_new
    
    @staticmethod
    def search_data(df: pd.DataFrame, query: str, columns: List[str] = None) -> pd.DataFrame:
        """搜索数据"""
        if df.empty or not query.strip():
            return df
        
        if columns is None:
            columns = df.columns.tolist()
        
        # 在指定列中搜索
        mask = pd.Series([False] * len(df))
        for col in columns:
            if col in df.columns:
                mask |= df[col].astype(str).str.contains(query, case=False, na=False)
        
        return df[mask]
    
    @staticmethod
    def sort_data(df: pd.DataFrame, columns: List[str], ascending: List[bool] = None) -> pd.DataFrame:
        """排序数据"""
        if df.empty or not columns:
            return df
        
        # 过滤存在的列
        valid_columns = [col for col in columns if col in df.columns]
        if not valid_columns:
            return df
        
        if ascending is None:
            ascending = [True] * len(valid_columns)
        else:
            # 确保ascending列表长度匹配
            ascending = ascending[:len(valid_columns)]
            while len(ascending) < len(valid_columns):
                ascending.append(True)
        
        return df.sort_values(by=valid_columns, ascending=ascending).reset_index(drop=True)
    
    @staticmethod
    def group_data(df: pd.DataFrame, group_columns: List[str], agg_functions: Dict[str, str] = None) -> pd.DataFrame:
        """分组数据"""
        if df.empty or not group_columns:
            return df
        
        # 过滤存在的列
        valid_columns = [col for col in group_columns if col in df.columns]
        if not valid_columns:
            return df
        
        if agg_functions is None:
            # 默认聚合函数
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            agg_functions = {col: 'sum' for col in numeric_columns if col not in valid_columns}
            
            # 对于非数值列，使用first
            other_columns = [col for col in df.columns if col not in valid_columns and col not in numeric_columns]
            for col in other_columns:
                agg_functions[col] = 'first'
        
        if not agg_functions:
            # 如果没有聚合函数，只返回分组信息
            return df.groupby(valid_columns).size().reset_index(name='计数')
        
        return df.groupby(valid_columns).agg(agg_functions).reset_index()
    
    @staticmethod
    def validate_data_types(df: pd.DataFrame, column_configs: Dict[str, Dict]) -> Dict[str, List[str]]:
        """验证数据类型"""
        errors = {}
        
        for col, config in column_configs.items():
            if col not in df.columns:
                continue
            
            col_errors = []
            col_type = config.get('type', 'text')
            
            for idx, value in enumerate(df[col]):
                if pd.isna(value) or value == "":
                    if config.get('required', False):
                        col_errors.append(f"行 {idx + 1}: 必填字段不能为空")
                    continue
                
                # 类型验证
                if col_type == 'number':
                    try:
                        float(value)
                    except (ValueError, TypeError):
                        col_errors.append(f"行 {idx + 1}: 不是有效的数字")
                
                elif col_type == 'integer':
                    try:
                        int(value)
                    except (ValueError, TypeError):
                        col_errors.append(f"行 {idx + 1}: 不是有效的整数")
                
                elif col_type == 'date':
                    try:
                        pd.to_datetime(value)
                    except:
                        col_errors.append(f"行 {idx + 1}: 不是有效的日期")
                
                elif col_type == 'email':
                    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                    if not re.match(email_pattern, str(value)):
                        col_errors.append(f"行 {idx + 1}: 不是有效的邮箱地址")
            
            if col_errors:
                errors[col] = col_errors
        
        return errors
    
    @staticmethod
    def clean_data(df: pd.DataFrame) -> pd.DataFrame:
        """清理数据"""
        cleaned_df = df.copy()
        
        # 移除完全空的行
        cleaned_df = cleaned_df.dropna(how='all')
        
        # 清理字符串列的前后空格
        string_columns = cleaned_df.select_dtypes(include=['object']).columns
        for col in string_columns:
            cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
            # 将'nan'字符串转换为NaN
            cleaned_df[col] = cleaned_df[col].replace('nan', np.nan)
        
        return cleaned_df.reset_index(drop=True)
    
    @staticmethod
    def convert_data_types(df: pd.DataFrame, type_mapping: Dict[str, str]) -> pd.DataFrame:
        """转换数据类型"""
        converted_df = df.copy()
        
        for col, target_type in type_mapping.items():
            if col not in converted_df.columns:
                continue
            
            try:
                if target_type == 'number':
                    converted_df[col] = pd.to_numeric(converted_df[col], errors='coerce')
                elif target_type == 'integer':
                    converted_df[col] = pd.to_numeric(converted_df[col], errors='coerce').astype('Int64')
                elif target_type == 'date':
                    converted_df[col] = pd.to_datetime(converted_df[col], errors='coerce')
                elif target_type == 'boolean':
                    converted_df[col] = converted_df[col].map({'True': True, 'False': False, True: True, False: False})
                elif target_type == 'string':
                    converted_df[col] = converted_df[col].astype(str)
            except Exception as e:
                print(f"转换列 {col} 到 {target_type} 时出错: {e}")
        
        return converted_df
    
    @staticmethod
    def create_tree_structure(df: pd.DataFrame, parent_col: str, child_col: str, level_col: str = 'level') -> pd.DataFrame:
        """创建树结构数据"""
        if df.empty or parent_col not in df.columns or child_col not in df.columns:
            return df
        
        tree_df = df.copy()
        tree_df[level_col] = 0
        
        # 构建父子关系映射
        parent_map = {}
        for _, row in tree_df.iterrows():
            parent = row[parent_col]
            child = row[child_col]
            if parent and parent != child:
                parent_map[child] = parent
        
        # 计算层级
        def get_level(item, visited=None):
            if visited is None:
                visited = set()
            if item in visited:  # 避免循环引用
                return 0
            if item not in parent_map:
                return 0
            visited.add(item)
            return 1 + get_level(parent_map[item], visited)
        
        for idx, row in tree_df.iterrows():
            tree_df.at[idx, level_col] = get_level(row[child_col])
        
        # 按层级和父子关系排序
        tree_df = tree_df.sort_values([level_col, parent_col, child_col]).reset_index(drop=True)
        
        return tree_df
    
    @staticmethod
    def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
        """获取数据摘要"""
        if df.empty:
            return {"rows": 0, "columns": 0, "summary": "空数据集"}
        
        summary = {
            "rows": len(df),
            "columns": len(df.columns),
            "memory_usage": df.memory_usage(deep=True).sum(),
            "dtypes": df.dtypes.to_dict(),
            "null_counts": df.isnull().sum().to_dict(),
            "column_stats": {}
        }
        
        for col in df.columns:
            col_summary = {
                "type": str(df[col].dtype),
                "null_count": df[col].isnull().sum(),
                "unique_count": df[col].nunique()
            }
            
            if df[col].dtype in ['int64', 'float64']:
                col_summary.update({
                    "mean": df[col].mean(),
                    "median": df[col].median(),
                    "min": df[col].min(),
                    "max": df[col].max(),
                    "std": df[col].std()
                })
            elif df[col].dtype == 'object':
                col_summary.update({
                    "most_common": df[col].mode().iloc[0] if not df[col].mode().empty else None,
                    "avg_length": df[col].astype(str).str.len().mean()
                })
            
            summary["column_stats"][col] = col_summary
        
        return summary 