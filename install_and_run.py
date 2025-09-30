"""
AI表格系统安装和运行脚本
自动检查依赖并启动应用
"""

import subprocess
import sys
import os
import importlib.util


def check_and_install_packages():
    """检查并安装所需包"""
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'plotly',
        'openpyxl',
        'xlsxwriter'
    ]
    
    missing_packages = []
    
    print("🔍 检查依赖包...")
    
    for package in required_packages:
        try:
            if package == 'streamlit':
                import streamlit
            elif package == 'pandas':
                import pandas
            elif package == 'numpy':
                import numpy
            elif package == 'plotly':
                import plotly
            elif package == 'openpyxl':
                import openpyxl
            elif package == 'xlsxwriter':
                import xlsxwriter
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n📦 开始安装缺失的包: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install"
            ] + missing_packages)
            print("✅ 所有依赖包安装完成")
        except subprocess.CalledProcessError:
            print("❌ 安装失败，请手动运行: pip install " + " ".join(missing_packages))
            return False
    else:
        print("✅ 所有依赖包已就绪")
    
    return True


def create_startup_script():
    """创建启动脚本"""
    if os.name == 'nt':  # Windows
        script_content = """@echo off
echo 🚀 启动AI表格系统...
streamlit run app.py
pause
"""
        with open("start.bat", "w", encoding="utf-8") as f:
            f.write(script_content)
        print("✅ 已创建 start.bat 启动脚本")
    
    else:  # Linux/Mac
        script_content = """#!/bin/bash
echo "🚀 启动AI表格系统..."
streamlit run app.py
"""
        with open("start.sh", "w") as f:
            f.write(script_content)
        os.chmod("start.sh", 0o755)
        print("✅ 已创建 start.sh 启动脚本")


def main():
    """主函数"""
    print("🤖 AI表格系统安装向导")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        return
    
    print(f"✅ Python版本: {sys.version}")
    
    # 检查并安装依赖
    if not check_and_install_packages():
        return
    
    # 创建启动脚本
    create_startup_script()
    
    print("\n" + "=" * 50)
    print("🎉 安装完成！")
    print("\n📝 使用说明:")
    print("1. 运行主应用: streamlit run app.py")
    print("2. 或使用启动脚本:")
    if os.name == 'nt':
        print("   - Windows: 双击 start.bat")
    else:
        print("   - Linux/Mac: ./start.sh")
    print("3. 浏览器访问: http://localhost:8501")
    
    print("\n🔧 集成到其他项目:")
    print("1. 复制 components/ 和 utils/ 文件夹到您的项目")
    print("2. 安装依赖: pip install -r requirements.txt")
    print("3. 导入使用: from components.table_core import AITable")
    
    print("\n📚 示例文件:")
    print("- app.py: 完整功能演示")
    print("- demo.py: 简化版演示")
    print("- integration_example.py: 集成示例")
    
    # 询问是否立即启动
    try:
        choice = input("\n🚀 是否立即启动应用? (y/n): ").lower()
        if choice in ['y', 'yes', '是', '']:
            print("🚀 启动应用...")
            subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n👋 再见！")


if __name__ == "__main__":
    main() 