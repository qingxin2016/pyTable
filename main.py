"""
AI表格系统主应用程序
Streamlit应用入口
"""

import streamlit as st
import pandas as pd
import json
from typing import Optional

# 导入自定义组件
from components.table_core import AITable
from components.column_types import ColumnType, ColumnConfig
from examples.sample_data import SampleDataGenerator


def init_session_state():
    """初始化session state"""
    if 'ai_table_instance' not in st.session_state:
        st.session_state.ai_table_instance = AITable()
    
    if 'show_add_column' not in st.session_state:
        st.session_state.show_add_column = False
    
    if 'show_search' not in st.session_state:
        st.session_state.show_search = False
    
    if 'show_grouping' not in st.session_state:
        st.session_state.show_grouping = False
    
    if 'show_formatting' not in st.session_state:
        st.session_state.show_formatting = False


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.title("⚙️ 设置面板")
        
        # 数据加载区域
        st.header("📁 数据管理")
        
        # 示例数据加载
        sample_generator = SampleDataGenerator()
        sample_data = sample_generator.render_sample_data_ui("sidebar_sample")
        
        if sample_data is not None:
            st.session_state.ai_table_instance.load_data(sample_data)
            st.rerun()
        
        st.divider()
        
        # 文件上传
        st.subheader("📂 文件导入")
        uploaded_file = st.file_uploader(
            "上传数据文件",
            type=['csv', 'xlsx', 'json'],
            key="file_uploader"
        )
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                elif uploaded_file.name.endswith('.xlsx'):
                    df = pd.read_excel(uploaded_file)
                elif uploaded_file.name.endswith('.json'):
                    df = pd.read_json(uploaded_file)
                else:
                    st.error("不支持的文件格式")
                    return
                
                st.session_state.ai_table_instance.load_data(df)
                st.success(f"✅ 成功导入 {len(df)} 行数据")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ 文件导入失败: {str(e)}")
        
        st.divider()
        
        # 配置导入导出
        st.subheader("⚙️ 配置管理")
        
        # 导出配置
        if st.button("💾 导出当前配置", key="export_config"):
            config = st.session_state.ai_table_instance.get_table_state()
            config_json = json.dumps(config, ensure_ascii=False, indent=2, default=str)
            
            st.download_button(
                label="下载配置文件",
                data=config_json,
                file_name=f"table_config_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        # 导入配置
        config_file = st.file_uploader(
            "导入配置文件",
            type=['json'],
            key="config_uploader"
        )
        
        if config_file is not None:
            try:
                config_data = json.load(config_file)
                st.session_state.ai_table_instance.load_table_state(config_data)
                st.success("✅ 配置导入成功")
                st.rerun()
            except Exception as e:
                st.error(f"❌ 配置导入失败: {str(e)}")
        
        st.divider()
        
        # 操作面板控制
        st.subheader("🎛️ 面板控制")
        
        # 切换面板显示状态
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔍 搜索面板", key="toggle_search"):
                st.session_state.show_search = not st.session_state.get('show_search', False)
                st.rerun()
            
            if st.button("📊 分组面板", key="toggle_grouping"):
                st.session_state.show_grouping = not st.session_state.get('show_grouping', False)
                st.rerun()
        
        with col2:
            if st.button("🎨 格式面板", key="toggle_formatting"):
                st.session_state.show_formatting = not st.session_state.get('show_formatting', False)
                st.rerun()
            
            if st.button("🗑️ 清空数据", key="clear_data"):
                if st.checkbox("确认清空所有数据", key="confirm_clear"):
                    st.session_state.ai_table_data = pd.DataFrame(columns=["列1", "列2", "列3"])
                    st.session_state.ai_table_column_configs = {}
                    st.success("✅ 数据已清空")
                    st.rerun()
        
        # 当前状态信息
        st.divider()
        st.subheader("📊 当前状态")
        
        current_data = st.session_state.get('ai_table_data', pd.DataFrame())
        if not current_data.empty:
            st.metric("数据行数", len(current_data))
            st.metric("数据列数", len(current_data.columns))
            st.metric("已配置列数", len(st.session_state.get('ai_table_column_configs', {})))
        else:
            st.info("暂无数据")


def render_header():
    """渲染页面头部"""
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
    
    .metric-container {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #007bff;
    }
    
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 0.75rem;
        border-radius: 4px;
        border: 1px solid #c3e6cb;
    }
    
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 4px;
        border: 1px solid #f5c6cb;
    }
    
    .info-message {
        background-color: #d1ecf1;
        color: #0c5460;
        padding: 0.75rem;
        border-radius: 4px;
        border: 1px solid #bee5eb;
    }
    </style>
    """, unsafe_allow_html=True)


def main():
    """主函数"""
    # 页面配置和样式
    render_header()
    
    # 初始化session state
    init_session_state()
    
    # 渲染侧边栏
    render_sidebar()
    
    # 主内容区域
    with st.container():
        # 应用标题和描述
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("""
            ## 🤖 AI智能表格系统
            
            **功能特性:**
            - ✅ 动态添加行和列
            - ✅ 多种列类型支持（文本、数字、日期、下拉框等）
            - ✅ 智能搜索和筛选
            - ✅ 数据分组和排序
            - ✅ 条件格式化和颜色填充
            - ✅ 树结构数据展示
            - ✅ 数据导出（CSV、Excel、JSON、HTML）
            - ✅ 模块化设计，易于集成
            """)
        
        with col2:
            # 快速操作按钮
            st.markdown("### 🚀 快速开始")
            
            if st.button("📋 创建新表格", key="create_new_table"):
                st.session_state.ai_table_instance = AITable()
                st.success("✅ 新表格已创建")
                st.rerun()
            
            if st.button("📊 加载员工示例", key="load_employee_sample"):
                sample_data = SampleDataGenerator.generate_employee_data(20)
                st.session_state.ai_table_instance.load_data(sample_data)
                st.success("✅ 员工示例数据已加载")
                st.rerun()
        
        st.divider()
        
        # 渲染主表格组件
        try:
            final_data = st.session_state.ai_table_instance.render()
            
            # 在页面底部显示一些统计信息
            if not final_data.empty:
                with st.expander("📈 快速统计", expanded=False):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("当前显示行数", len(final_data))
                    
                    with col2:
                        numeric_cols = final_data.select_dtypes(include=['number']).columns
                        st.metric("数值列数", len(numeric_cols))
                    
                    with col3:
                        null_count = final_data.isnull().sum().sum()
                        st.metric("空值总数", null_count)
                    
                    with col4:
                        memory_usage = final_data.memory_usage(deep=True).sum() / 1024
                        st.metric("内存使用", f"{memory_usage:.1f} KB")
        
        except Exception as e:
            st.error(f"❌ 表格渲染出错: {str(e)}")
            st.write("**错误详情:**")
            st.code(str(e))
    
    # 页脚信息
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>🤖 AI智能表格系统 | 基于 Streamlit 构建 | 支持模块化集成</p>
    </div>
    """, unsafe_allow_html=True)


def create_api_interface():
    """创建API接口供其他系统集成"""
    class TableAPI:
        """表格API接口"""
        
        def __init__(self, initial_data: pd.DataFrame = None):
            self.table = AITable(initial_data)
        
        def add_data(self, data: pd.DataFrame) -> bool:
            """添加数据"""
            try:
                self.table.load_data(data)
                return True
            except Exception:
                return False
        
        def get_data(self) -> pd.DataFrame:
            """获取当前数据"""
            return self.table.get_current_data()
        
        def add_column(self, name: str, column_type: str, **kwargs) -> bool:
            """添加列"""
            try:
                config = ColumnConfig(
                    name=name,
                    type=ColumnType(column_type),
                    **kwargs
                )
                self.table.add_column_config(name, config)
                return True
            except Exception:
                return False
        
        def export_data(self, format_type: str = "csv") -> bytes:
            """导出数据"""
            current_data = self.table.get_current_data()
            
            if format_type.lower() == "csv":
                return self.table.export_manager.to_csv(current_data)
            elif format_type.lower() == "excel":
                return self.table.export_manager.to_excel(current_data)
            elif format_type.lower() == "json":
                return self.table.export_manager.to_json(current_data).encode('utf-8')
            else:
                raise ValueError(f"不支持的导出格式: {format_type}")
        
        def get_config(self) -> dict:
            """获取表格配置"""
            return self.table.get_table_state()
        
        def load_config(self, config: dict) -> bool:
            """加载表格配置"""
            try:
                self.table.load_table_state(config)
                return True
            except Exception:
                return False
    
    return TableAPI


# 使用示例函数
def usage_example():
    """使用示例"""
    st.header("💡 集成使用示例")
    
    with st.expander("📝 Python代码示例"):
        st.code("""
# 基本使用
from components.table_core import AITable
from components.column_types import ColumnType, ColumnConfig
import pandas as pd

# 创建表格实例
table = AITable()

# 加载数据
data = pd.DataFrame({
    'ID': [1, 2, 3],
    '姓名': ['张三', '李四', '王五'],
    '年龄': [25, 30, 35]
})
table.load_data(data)

# 添加列配置
age_config = ColumnConfig(
    name="年龄",
    type=ColumnType.INTEGER,
    min_value=0,
    max_value=100,
    required=True
)
table.add_column_config("年龄", age_config)

# 在Streamlit中渲染
result_data = table.render()
        """, language="python")
    
    with st.expander("🔌 API集成示例"):
        st.code("""
# API接口使用
from main import create_api_interface
import pandas as pd

# 创建API实例
api = create_api_interface()

# 添加数据
data = pd.DataFrame({'name': ['Alice', 'Bob'], 'age': [25, 30]})
api.add_data(data)

# 添加列配置
api.add_column('age', 'integer', min_value=0, max_value=120)

# 获取处理后的数据
result = api.get_data()

# 导出数据
csv_data = api.export_data('csv')
excel_data = api.export_data('excel')

# 保存/加载配置
config = api.get_config()
api.load_config(config)
        """, language="python")
    
    with st.expander("🌐 Web集成示例"):
        st.code("""
# 集成到其他Streamlit应用
import streamlit as st
from components import AITable

def your_app():
    st.title("你的应用")
    
    # 创建表格组件
    table = AITable()
    
    # 在你的应用中使用
    with st.container():
        data = table.render()
        
        # 使用处理后的数据
        if not data.empty:
            st.write("处理后的数据:")
            st.dataframe(data)

if __name__ == "__main__":
    your_app()
        """, language="python")


if __name__ == "__main__":
    # 检查是否在示例模式
    if st.sidebar.checkbox("💡 显示使用示例", key="show_examples"):
        usage_example()
    else:
        main() 