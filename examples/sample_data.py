"""
示例数据生成器
提供各种类型的示例数据用于测试表格功能
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
import random


class SampleDataGenerator:
    """示例数据生成器"""
    
    @staticmethod
    def generate_employee_data(num_rows: int = 50) -> pd.DataFrame:
        """生成员工数据示例"""
        np.random.seed(42)
        random.seed(42)
        
        departments = ["技术部", "销售部", "市场部", "人事部", "财务部", "运营部"]
        positions = ["经理", "专员", "主管", "总监", "助理", "实习生"]
        cities = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "南京"]
        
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
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_project_data(num_rows: int = 30) -> pd.DataFrame:
        """生成项目数据示例"""
        np.random.seed(42)
        random.seed(42)
        
        project_types = ["Web开发", "移动应用", "数据分析", "AI/ML", "基础设施", "测试"]
        priorities = ["高", "中", "低"]
        statuses = ["计划中", "进行中", "测试中", "已完成", "暂停", "取消"]
        
        # 生成树结构数据
        projects = []
        for i in range(num_rows):
            if i < 10:  # 主项目
                parent_id = None
                project_name = f"主项目-{i+1}"
            else:  # 子项目
                parent_id = f"PROJ{1000 + (i % 10)}"
                project_name = f"子项目-{i+1}"
            
            projects.append({
                "项目ID": f"PROJ{1000 + i}",
                "父项目ID": parent_id,
                "项目名称": project_name,
                "项目类型": np.random.choice(project_types),
                "优先级": np.random.choice(priorities),
                "状态": np.random.choice(statuses),
                "开始日期": datetime.now() - timedelta(days=np.random.randint(1, 365)),
                "结束日期": datetime.now() + timedelta(days=np.random.randint(1, 200)),
                "预算": np.random.randint(10000, 1000000),
                "实际花费": np.random.randint(5000, 800000),
                "完成百分比": np.random.randint(0, 101),
                "负责人": f"负责人{np.random.randint(1, 20)}",
                "团队规模": np.random.randint(2, 15),
                "风险等级": np.random.choice(["低", "中", "高"], p=[0.5, 0.3, 0.2])
            })
        
        return pd.DataFrame(projects)
    
    @staticmethod
    def generate_sales_data(num_rows: int = 100) -> pd.DataFrame:
        """生成销售数据示例"""
        np.random.seed(42)
        random.seed(42)
        
        products = ["产品A", "产品B", "产品C", "产品D", "产品E"]
        regions = ["华北", "华东", "华南", "华中", "西北", "西南", "东北"]
        channels = ["线上", "线下", "代理商", "直销"]
        
        data = {
            "订单ID": [f"ORD{10000 + i}" for i in range(num_rows)],
            "产品名称": np.random.choice(products, num_rows),
            "销售区域": np.random.choice(regions, num_rows),
            "销售渠道": np.random.choice(channels, num_rows),
            "订单日期": pd.date_range(start='2024-01-01', end='2024-12-31', periods=num_rows),
            "数量": np.random.randint(1, 100, num_rows),
            "单价": np.random.uniform(10, 1000, num_rows).round(2),
            "总金额": None,  # 计算字段
            "客户ID": [f"CUST{5000 + np.random.randint(1, 200)}" for _ in range(num_rows)],
            "销售员": [f"销售员{np.random.randint(1, 20)}" for _ in range(num_rows)],
            "客户满意度": np.random.randint(1, 6, num_rows),
            "是否新客户": np.random.choice([True, False], num_rows, p=[0.3, 0.7]),
            "备注": [f"备注信息{i+1}" if np.random.random() > 0.7 else "" for i in range(num_rows)]
        }
        
        df = pd.DataFrame(data)
        # 计算总金额
        df["总金额"] = df["数量"] * df["单价"]
        df["总金额"] = df["总金额"].round(2)
        
        return df
    
    @staticmethod
    def generate_inventory_data(num_rows: int = 80) -> pd.DataFrame:
        """生成库存数据示例"""
        np.random.seed(42)
        random.seed(42)
        
        categories = ["电子产品", "家具", "服装", "食品", "图书", "体育用品"]
        suppliers = ["供应商A", "供应商B", "供应商C", "供应商D", "供应商E"]
        warehouses = ["北京仓", "上海仓", "广州仓", "成都仓"]
        
        data = {
            "产品编码": [f"SKU{20000 + i}" for i in range(num_rows)],
            "产品名称": [f"产品{i+1}" for i in range(num_rows)],
            "产品类别": np.random.choice(categories, num_rows),
            "供应商": np.random.choice(suppliers, num_rows),
            "仓库": np.random.choice(warehouses, num_rows),
            "当前库存": np.random.randint(0, 1000, num_rows),
            "安全库存": np.random.randint(10, 200, num_rows),
            "最大库存": np.random.randint(500, 2000, num_rows),
            "采购价格": np.random.uniform(5, 500, num_rows).round(2),
            "销售价格": np.random.uniform(10, 800, num_rows).round(2),
            "上次进货日期": pd.date_range(start='2024-01-01', end='2024-12-31', periods=num_rows),
            "保质期": pd.date_range(start='2025-01-01', end='2026-12-31', periods=num_rows),
            "库存状态": None,  # 根据库存量计算
            "月销售量": np.random.randint(0, 200, num_rows),
            "库存周转率": np.random.uniform(0.1, 5.0, num_rows).round(2)
        }
        
        df = pd.DataFrame(data)
        
        # 计算库存状态
        def get_stock_status(row):
            if row["当前库存"] == 0:
                return "缺货"
            elif row["当前库存"] <= row["安全库存"]:
                return "低库存"
            elif row["当前库存"] >= row["最大库存"] * 0.9:
                return "高库存"
            else:
                return "正常"
        
        df["库存状态"] = df.apply(get_stock_status, axis=1)
        
        return df
    
    @staticmethod
    def generate_financial_data(num_rows: int = 60) -> pd.DataFrame:
        """生成财务数据示例"""
        np.random.seed(42)
        random.seed(42)
        
        account_types = ["资产", "负债", "权益", "收入", "费用"]
        currencies = ["CNY", "USD", "EUR", "JPY"]
        
        data = {
            "科目编码": [f"ACC{30000 + i}" for i in range(num_rows)],
            "科目名称": [f"会计科目{i+1}" for i in range(num_rows)],
            "科目类型": np.random.choice(account_types, num_rows),
            "期初余额": np.random.uniform(-100000, 500000, num_rows).round(2),
            "本期借方": np.random.uniform(0, 200000, num_rows).round(2),
            "本期贷方": np.random.uniform(0, 200000, num_rows).round(2),
            "期末余额": None,  # 计算字段
            "币种": np.random.choice(currencies, num_rows, p=[0.7, 0.2, 0.05, 0.05]),
            "记账日期": pd.date_range(start='2024-01-01', end='2024-12-31', periods=num_rows),
            "凭证号": [f"VOU{40000 + np.random.randint(1, 1000)}" for _ in range(num_rows)],
            "摘要": [f"业务摘要{i+1}" for i in range(num_rows)],
            "审核状态": np.random.choice(["待审核", "已审核", "已过账"], num_rows, p=[0.2, 0.3, 0.5]),
            "是否调整分录": np.random.choice([True, False], num_rows, p=[0.1, 0.9])
        }
        
        df = pd.DataFrame(data)
        # 计算期末余额
        df["期末余额"] = df["期初余额"] + df["本期借方"] - df["本期贷方"]
        df["期末余额"] = df["期末余额"].round(2)
        
        return df
    
    @staticmethod
    def get_sample_data_options() -> Dict[str, str]:
        """获取示例数据选项"""
        return {
            "员工管理": "generate_employee_data",
            "项目管理": "generate_project_data", 
            "销售数据": "generate_sales_data",
            "库存管理": "generate_inventory_data",
            "财务数据": "generate_financial_data"
        }
    
    def generate_sample_data(self, data_type: str, num_rows: int = 50) -> pd.DataFrame:
        """生成指定类型的示例数据"""
        generators = {
            "员工管理": self.generate_employee_data,
            "项目管理": self.generate_project_data,
            "销售数据": self.generate_sales_data,
            "库存管理": self.generate_inventory_data,
            "财务数据": self.generate_financial_data
        }
        
        if data_type in generators:
            return generators[data_type](num_rows)
        else:
            return pd.DataFrame()
    
    def render_sample_data_ui(self, key_prefix: str = "sample") -> Optional[pd.DataFrame]:
        """渲染示例数据选择UI"""
        st.subheader("📋 加载示例数据")
        
        col1, col2 = st.columns(2)
        
        with col1:
            data_type = st.selectbox(
                "选择示例数据类型",
                options=list(self.get_sample_data_options().keys()),
                key=f"{key_prefix}_type"
            )
        
        with col2:
            num_rows = st.slider(
                "数据行数",
                min_value=10,
                max_value=200,
                value=50,
                step=10,
                key=f"{key_prefix}_rows"
            )
        
        if st.button("🚀 加载示例数据", key=f"{key_prefix}_load"):
            sample_data = self.generate_sample_data(data_type, num_rows)
            st.success(f"✅ 已加载 {data_type} 示例数据 ({len(sample_data)} 行)")
            return sample_data
        
        return None 