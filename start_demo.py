"""
Evidently 演示项目一键启动脚本

这个脚本会：
1. 启动 Evidently UI 服务
2. 自动创建演示项目 (Bikes 和 Reviews)
3. 打开浏览器显示效果

使用方法：
    python start_demo.py
"""

import os
import sys
import time
import threading
import webbrowser
from typing import Optional

import requests


def check_evidently_installed():
    try:
        import evidently
        return True
    except ImportError:
        return False


def is_server_running(host: str = "127.0.0.1", port: int = 8000, timeout: float = 1.0) -> bool:
    try:
        response = requests.get(f"http://{host}:{port}/api/version", timeout=timeout)
        return response.status_code == 200
    except Exception:
        return False


def wait_for_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    max_wait: float = 30.0,
    check_interval: float = 0.5,
) -> bool:
    start_time = time.time()
    while time.time() - start_time < max_wait:
        if is_server_running(host, port):
            return True
        time.sleep(check_interval)
    return False


def create_demo_projects(
    host: str = "127.0.0.1",
    port: int = 8000,
    projects: Optional[list] = None,
):
    from evidently.ui.workspace import RemoteWorkspace
    from evidently.ui.service.demo_projects import DEMO_PROJECTS

    if projects is None:
        projects = list(DEMO_PROJECTS.keys())

    workspace_url = f"http://{host}:{port}"
    ws = RemoteWorkspace(workspace_url)

    existing_projects = {p.name for p in ws.list_projects()}

    for project_name in projects:
        if project_name not in DEMO_PROJECTS:
            print(f"  [警告] 未知的演示项目: {project_name}")
            continue

        demo_project = DEMO_PROJECTS[project_name]

        if demo_project.name in existing_projects:
            print(f"  [跳过] 项目 '{demo_project.name}' 已存在")
            continue

        print(f"  [创建] 正在生成演示项目: {demo_project.name}...")
        try:
            demo_project.create(ws)
            print(f"  [完成] 项目 '{demo_project.name}' 创建成功")
        except Exception as e:
            print(f"  [错误] 创建项目 '{demo_project.name}' 失败: {e}")


def start_ui_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    workspace: str = "workspace",
    demo_projects: Optional[str] = None,
):
    from evidently.ui.service.app import run_local

    def run_server():
        try:
            run_local(host=host, port=port, workspace=workspace)
        except Exception as e:
            print(f"UI 服务错误: {e}")

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    return server_thread


def main():
    print("=" * 60)
    print("  Evidently 演示项目启动器")
    print("=" * 60)
    print()

    host = "127.0.0.1"
    port = 8000
    workspace = "workspace"

    print("[步骤 1] 检查 Evidently 安装...")
    if not check_evidently_installed():
        print("  [错误] Evidently 未安装")
        print("  请运行: pip install evidently")
        print("  或在开发模式下: pip install -e .")
        sys.exit(1)
    print("  [完成] Evidently 已安装")
    print()

    print("[步骤 2] 检查服务是否已运行...")
    if is_server_running(host, port):
        print(f"  [信息] 服务已在 http://{host}:{port} 运行")
        server_thread = None
    else:
        print(f"  [启动] 正在启动 UI 服务 (http://{host}:{port})...")
        server_thread = start_ui_server(host=host, port=port, workspace=workspace)

        print("  [等待] 等待服务启动...")
        if not wait_for_server(host, port, max_wait=20.0):
            print("  [错误] 服务启动超时")
            sys.exit(1)
        print("  [完成] 服务已启动")
    print()

    print("[步骤 3] 创建演示项目...")
    print("  这可能需要一些时间，首次运行需要下载或处理数据...")
    print()
    try:
        create_demo_projects(host=host, port=port)
    except Exception as e:
        print(f"  [错误] 创建演示项目失败: {e}")
        print("  您可以稍后手动运行: python -c \"from evidently.ui.service.demo_projects import DEMO_PROJECTS; DEMO_PROJECTS['bikes'].create('workspace')\"")
    print()

    print("[步骤 4] 打开浏览器...")
    url = f"http://{host}:{port}"
    print(f"  [打开] {url}")
    try:
        webbrowser.open(url)
    except Exception:
        print(f"  [提示] 请手动在浏览器中打开: {url}")
    print()

    print("=" * 60)
    print("  启动完成!")
    print("=" * 60)
    print()
    print("  访问地址:")
    print(f"    http://{host}:{port}")
    print()
    print("  演示项目:")
    print("    - Demo project - Bikes (自行车需求预测)")
    print("    - Demo project - Reviews (电商评论分类)")
    print()
    print("  操作说明:")
    print("    1. 在浏览器中打开上述地址")
    print("    2. 点击项目卡片进入项目详情")
    print("    3. 查看 Dashboard、Reports、Snapshots 等页面")
    print()
    print("  按 Ctrl+C 停止服务")
    print("=" * 60)

    try:
        if server_thread:
            while server_thread.is_alive():
                time.sleep(1)
        else:
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        print()
        print("  [停止] 服务已停止")
        sys.exit(0)


if __name__ == "__main__":
    main()
