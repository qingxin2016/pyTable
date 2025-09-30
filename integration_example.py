"""
集成示例 - 展示如何在其他项目中使用AI表格系统
"""

import streamlit as st
import pandas as pd
import sys
import os

# 添加项目路径到sys.path，以便导入组件
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from components.table_core import AITable
    from components.column_types import ColumnType, ColumnConfig
    from examples.sample_data import SampleDataGenerator
except ImportError:
    st.error("请确保所有依赖模块都已正确安装")
    st.stop()


class MyBusinessApp:
    """示例业务应用"""
    
    def __init__(self):
        self.table = AITable()
        self.sample_generator = SampleDataGenerator()
    
    def render_custom_header(self):
        """自定义应用头部"""
        st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; text-align: center; margin: 0;'>
                🏢 我的业务管理系统
            </h1>
            <p style='color: white; text-align: center; margin: 0.5rem 0 0 0;'>
                集成AI智能表格的企业级应用示例
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def setup_employee_table(self):
        """设置员工表格配置"""
        # 预配置员工管理表格的列类型
        configs = {
            "员工ID": ColumnConfig(
                name="员工ID",
                type=ColumnType.TEXT,
                required=True,
                help_text="唯一员工标识符"
            ),
            "姓名": ColumnConfig(
                name="姓名",
                type=ColumnType.TEXT,
                required=True,
                help_text="员工姓名"
            ),
            "部门": ColumnConfig(
                name="部门",
                type=ColumnType.SELECT,
                options=["技术部", "销售部", "市场部", "人事部", "财务部", "运营部"],
                required=True
            ),
            "职位": ColumnConfig(
                name="职位",
                type=ColumnType.SELECT,
                options=["实习生", "专员", "主管", "经理", "总监"],
                required=True
            ),
            "薪资": ColumnConfig(
                name="薪资",
                type=ColumnType.NUMBER,
                min_value=3000,
                max_value=100000,
                step=1000,
                format="{:.0f}",
                help_text="月薪（元）"
            ),
            "入职日期": ColumnConfig(
                name="入职日期",
                type=ColumnType.DATE,
                required=True
            ),
            "绩效评分": ColumnConfig(
                name="绩效评分",
                type=ColumnType.RATING,
                min_value=1,
                max_value=5,
                help_text="1-5分绩效评价"
            ),
            "项目完成度": ColumnConfig(
                name="项目完成度",
                type=ColumnType.PROGRESS,
                help_text="当前项目完成百分比"
            ),
            "在职状态": ColumnConfig(
                name="在职状态",
                type=ColumnType.SELECT,
                options=["在职", "离职", "休假"]
            ),
            "是否管理岗": ColumnConfig(
                name="是否管理岗",
                type=ColumnType.BOOLEAN
            )
        }
        
        # 添加所有列配置
        for col_name, config in configs.items():
            self.table.add_column_config(col_name, config)
    
    def render_dashboard(self):
        """渲染业务仪表板"""
        current_data = self.table.get_current_data()
        
        if current_data.empty:
            return
        
        st.subheader("📊 业务仪表板")
        
        # 业务指标
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_employees = len(current_data)
            st.metric("👥 总员工数", total_employees)
        
        with col2:
            if "薪资" in current_data.columns:
                avg_salary = current_data["薪资"].mean()
                st.metric("💰 平均薪资", f"¥{avg_salary:,.0f}")
        
        with col3:
            if "部门" in current_data.columns:
                dept_count = current_data["部门"].nunique()
                st.metric("🏢 部门数量", dept_count)
        
        with col4:
            if "在职状态" in current_data.columns:
                active_employees = len(current_data[current_data["在职状态"] == "在职"])
                st.metric("✅ 在职人数", active_employees)
        
        # 图表分析
        if len(current_data) > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                if "部门" in current_data.columns:
                    dept_counts = current_data["部门"].value_counts()
                    st.subheader("👥 部门人员分布")
                    st.bar_chart(dept_counts)
            
            with col2:
                if "绩效评分" in current_data.columns:
                    st.subheader("⭐ 绩效评分分布")
                    score_counts = current_data["绩效评分"].value_counts().sort_index()
                    st.bar_chart(score_counts)
    
    def render_business_actions(self):
        """渲染业务操作"""
        st.subheader("⚡ 业务操作")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 生成月度报告", key="monthly_report"):
                current_data = self.table.get_current_data()
                if not current_data.empty:
                    st.success("✅ 月度报告生成中...")
                    # 这里可以集成实际的报告生成逻辑
                    with st.expander("📋 报告预览"):
                        st.write("**员工总数**:", len(current_data))
                        if "部门" in current_data.columns:
                            st.write("**部门分布**:")
                            st.write(current_data["部门"].value_counts())
        
        with col2:
            if st.button("📧 发送通知", key="send_notification"):
                st.success("✅ 通知发送功能演示")
                st.info("📧 这里可以集成邮件发送、短信通知等功能")
        
        with col3:
            if st.button("🔄 同步外部系统", key="sync_external"):
                st.success("✅ 外部系统同步演示")
                st.info("🔗 这里可以集成ERP、CRM等外部系统接口")
    
    def run(self):
        """运行应用"""
        # 自定义头部
        self.render_custom_header()
        
        # 如果没有数据，先加载示例数据
        if st.session_state.table_data.empty:
            if st.button("🚀 开始体验 - 加载员工数据", key="init_demo"):
                sample_data = self.sample_generator.generate_employee_data(25)
                self.table.load_data(sample_data)
                self.setup_employee_table()
                st.success("✅ 演示数据已加载，表格配置已完成")
                st.rerun()
            
            st.markdown("""
            <div style='text-align: center; padding: 2rem; background-color: #f8f9fa; border-radius: 10px; margin: 2rem 0;'>
                <h3>👋 欢迎使用AI智能表格系统集成演示</h3>
                <p>点击上方按钮开始体验，或使用侧边栏加载您自己的数据</p>
            </div>
            """, unsafe_allow_html=True)
            return
        
        # 业务仪表板
        self.render_dashboard()
        
        # 业务操作
        self.render_business_actions()
        
        st.divider()
        
        # 主表格组件
        st.markdown("### 📊 员工数据管理")
        
        try:
            # 渲染表格
            result_data = self.table.render()
            
            # 显示处理结果
            if not result_data.equals(st.session_state.table_data):
                st.markdown("""
                <div class="success-box">
                    <strong>✅ 数据已更新</strong><br>
                    表格数据已根据您的操作进行了更新
                </div>
                """, unsafe_allow_html=True)
        
        except Exception as e:
            st.error(f"❌ 表格渲染出错: {str(e)}")


def standalone_integration_example():
    """独立集成示例"""
    st.title("🔌 独立集成示例")
    
    st.markdown("""
    ### 如何在您的项目中集成AI表格系统
    
    **第一步**: 安装依赖
    ```bash
    pip install -r requirements.txt
    ```
    
    **第二步**: 导入组件
    ```python
    from components.table_core import AITable
    from components.column_types import ColumnType, ColumnConfig
    ```
    
    **第三步**: 集成到您的应用
    """)
    
    # 代码示例
    with st.expander("💻 完整代码示例"):
        st.code('''
import streamlit as st
import pandas as pd
from components.table_core import AITable
from components.column_types import ColumnType, ColumnConfig

def my_app():
    st.title("我的应用 + AI表格")
    
    # 创建表格实例
    table = AITable()
    
    # 准备数据
    data = pd.DataFrame({
        "产品名称": ["产品A", "产品B", "产品C"],
        "价格": [100, 200, 150],
        "库存": [50, 30, 80],
        "状态": ["有货", "缺货", "有货"]
    })
    
    # 加载数据
    table.load_data(data)
    
    # 配置列类型
    price_config = ColumnConfig(
        name="价格",
        type=ColumnType.NUMBER,
        min_value=0,
        format="{:.2f}",
        help_text="产品价格（元）"
    )
    table.add_column_config("价格", price_config)
    
    status_config = ColumnConfig(
        name="状态",
        type=ColumnType.SELECT,
        options=["有货", "缺货", "预售"],
        required=True
    )
    table.add_column_config("状态", status_config)
    
    # 渲染表格
    result = table.render()
    
    # 使用处理后的数据
    st.write("处理后的数据行数:", len(result))
    
    return result

if __name__ == "__main__":
    my_app()
        ''', language="python")
    
    # 实际演示
    st.subheader("🎯 实时演示")
    
    # 创建简单的表格实例
    if 'demo_table' not in st.session_state:
        st.session_state.demo_table = AITable()
        
        # 加载演示数据
        demo_data = pd.DataFrame({
            "产品名称": ["笔记本电脑", "智能手机", "平板电脑"],
            "价格": [5999, 3999, 2999],
            "库存数量": [25, 50, 30],
            "状态": ["有货", "有货", "缺货"],
            "上架日期": pd.date_range(start='2024-01-01', periods=3, freq='M')
        })
        
        st.session_state.demo_table.load_data(demo_data)
    
    # 配置演示表格的列
    demo_result = st.session_state.demo_table.render()
    
    st.markdown("""
    <div class="success-box">
        <strong>🎉 集成成功！</strong><br>
        上面的表格就是集成AI表格系统的效果，您可以：<br>
        • 编辑数据 • 添加行列 • 搜索筛选 • 导出数据
    </div>
    """, unsafe_allow_html=True)


def main():
    """主程序入口"""
    st.set_page_config(
        page_title="AI表格系统集成演示",
        page_icon="🔌",
        layout="wide"
    )
    
    # 选择演示模式
    demo_mode = st.sidebar.selectbox(
        "选择演示模式",
        options=["完整业务应用演示", "独立集成示例"],
        key="demo_mode"
    )
    
    if demo_mode == "完整业务应用演示":
        app = MyBusinessApp()
        app.run()
    else:
        standalone_integration_example()


if __name__ == "__main__":
    main() 