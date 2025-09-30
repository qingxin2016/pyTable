"""
数据导出管理器
支持多种格式的数据导出
"""

import pandas as pd
import streamlit as st
from typing import Dict, Any, Optional
import json
import io
from datetime import datetime
import xlsxwriter
import openpyxl


class ExportManager:
    """导出管理器"""
    
    @staticmethod
    def to_csv(df: pd.DataFrame, filename: str = None) -> bytes:
        """导出为CSV格式"""
        if filename is None:
            filename = f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        buffer = io.StringIO()
        df.to_csv(buffer, index=False, encoding='utf-8-sig')
        return buffer.getvalue().encode('utf-8-sig')
    
    @staticmethod
    def to_excel(df: pd.DataFrame, filename: str = None, sheet_name: str = "数据") -> bytes:
        """导出为Excel格式"""
        if filename is None:
            filename = f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # 获取工作表和工作簿对象
            workbook = writer.book
            worksheet = writer.sheets[sheet_name]
            
            # 设置列宽自适应
            for i, column in enumerate(df.columns):
                column_len = max(
                    df[column].astype(str).str.len().max(),
                    len(str(column))
                ) + 2
                worksheet.set_column(i, i, min(column_len, 50))
            
            # 添加表头格式
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': True,
                'valign': 'top',
                'fg_color': '#D7E4BC',
                'border': 1
            })
            
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
        
        return buffer.getvalue()
    
    @staticmethod
    def to_json(df: pd.DataFrame, filename: str = None, orient: str = 'records') -> str:
        """导出为JSON格式"""
        if filename is None:
            filename = f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # 处理日期时间类型
        df_copy = df.copy()
        for col in df_copy.columns:
            if pd.api.types.is_datetime64_any_dtype(df_copy[col]):
                df_copy[col] = df_copy[col].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        return df_copy.to_json(orient=orient, force_ascii=False, indent=2)
    
    @staticmethod
    def to_html(df: pd.DataFrame, filename: str = None, include_styles: bool = True) -> str:
        """导出为HTML格式"""
        if filename is None:
            filename = f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        if include_styles:
            styles = """
            <style>
                table { 
                    border-collapse: collapse; 
                    width: 100%; 
                    font-family: Arial, sans-serif;
                }
                th, td { 
                    border: 1px solid #ddd; 
                    padding: 8px; 
                    text-align: left; 
                }
                th { 
                    background-color: #f2f2f2; 
                    font-weight: bold;
                }
                tr:nth-child(even) { 
                    background-color: #f9f9f9; 
                }
                tr:hover { 
                    background-color: #f5f5f5; 
                }
            </style>
            """
            html = styles + df.to_html(index=False, escape=False)
        else:
            html = df.to_html(index=False, escape=False)
        
        return html
    
    @staticmethod
    def export_table_config(column_configs: Dict[str, Any], filters: Dict[str, Any] = None, 
                           formatters: Dict[str, Any] = None) -> str:
        """导出表格配置"""
        config = {
            "timestamp": datetime.now().isoformat(),
            "column_configs": column_configs,
            "filters": filters or {},
            "formatters": formatters or {}
        }
        return json.dumps(config, ensure_ascii=False, indent=2)
    
    @staticmethod
    def import_table_config(config_json: str) -> Dict[str, Any]:
        """导入表格配置"""
        try:
            return json.loads(config_json)
        except json.JSONDecodeError as e:
            raise ValueError(f"配置文件格式错误: {e}")
    
    def render_export_ui(self, df: pd.DataFrame, 
                        column_configs: Dict[str, Any] = None,
                        filters: Dict[str, Any] = None,
                        formatters: Dict[str, Any] = None,
                        key_prefix: str = "export") -> None:
        """渲染导出UI"""
        st.subheader("📤 数据导出")
        
        if df.empty:
            st.warning("没有数据可供导出")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            export_format = st.selectbox(
                "选择导出格式",
                options=["CSV", "Excel", "JSON", "HTML"],
                key=f"{key_prefix}_format"
            )
            
            custom_filename = st.text_input(
                "自定义文件名（可选）",
                placeholder="留空使用默认名称",
                key=f"{key_prefix}_filename"
            )
        
        with col2:
            st.metric("数据行数", len(df))
            st.metric("数据列数", len(df.columns))
        
        # 导出选项
        include_index = st.checkbox("包含行索引", key=f"{key_prefix}_index")
        
        if export_format == "JSON":
            json_orient = st.selectbox(
                "JSON格式",
                options=["records", "index", "values", "table"],
                key=f"{key_prefix}_json_orient"
            )
        
        # 导出按钮
        if st.button("🚀 导出数据", key=f"{key_prefix}_button"):
            try:
                filename = custom_filename.strip() if custom_filename.strip() else None
                
                if export_format == "CSV":
                    data = self.to_csv(df, filename)
                    st.download_button(
                        label="下载 CSV 文件",
                        data=data,
                        file_name=filename or f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                elif export_format == "Excel":
                    data = self.to_excel(df, filename)
                    st.download_button(
                        label="下载 Excel 文件",
                        data=data,
                        file_name=filename or f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                
                elif export_format == "JSON":
                    data = self.to_json(df, filename, json_orient)
                    st.download_button(
                        label="下载 JSON 文件",
                        data=data,
                        file_name=filename or f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                
                elif export_format == "HTML":
                    data = self.to_html(df, filename)
                    st.download_button(
                        label="下载 HTML 文件",
                        data=data,
                        file_name=filename or f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                        mime="text/html"
                    )
                
                st.success("✅ 导出成功！")
                
            except Exception as e:
                st.error(f"❌ 导出失败: {str(e)}")
        
        # 导出配置
        with st.expander("📋 导出表格配置"):
            if column_configs or filters or formatters:
                config_data = self.export_table_config(
                    column_configs or {},
                    filters,
                    formatters
                )
                
                st.download_button(
                    label="下载表格配置",
                    data=config_data,
                    file_name=f"table_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
                
                # 显示配置预览
                with st.expander("配置预览"):
                    st.code(config_data, language="json")
            else:
                st.info("暂无配置可供导出") 