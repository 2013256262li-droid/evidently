import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=== 详细诊断 API 500 错误 ===\n")

print("1. 测试直接调用 project_manager...")
from evidently.ui.service.storage.local import create_local_project_manager
from evidently.ui.service.storage.common import NoopAuthManager
from evidently.ui.service.type_aliases import ZERO_UUID
import asyncio

project_manager = create_local_project_manager('workspace', False, NoopAuthManager())
print(f"   project_manager 创建成功: {project_manager}")

projects = asyncio.run(project_manager.list_projects(ZERO_UUID, None, None))
print(f"   项目数量: {len(projects)}")
for p in projects:
    print(f"   - {p.name}")

print("\n2. 测试完整的依赖注入流程...")
from evidently.ui.service.app import create_app, get_config
from litestar.testing import TestClient

config = get_config(workspace='workspace')
app = create_app(config)

print(f"   应用创建成功: {app}")
print(f"   路由数量: {len(app.routes)}")
print(f"   依赖列表: {list(app.dependencies.keys())}")

print("\n3. 测试 project_manager 依赖...")
from litestar.di import Provide
from litestar import Router

print(f"   app.dependencies['project_manager']: {app.dependencies.get('project_manager')}")

print("\n4. 测试手动调用依赖...")
try:
    from litestar.testing import AsyncTestClient
    import httpx
    
    print("\n   用 TestClient 测试 /api/projects...")
    with TestClient(app) as client:
        response = client.get('/api/projects')
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text}")
        
        if response.status_code == 500:
            print("\n   检查服务日志...")
            # 尝试获取更详细的错误信息
            
            print("\n   测试手动调用 list_projects...")
            from evidently.ui.service.managers.projects import ProjectManager
            
            # 尝试直接调用依赖
            print("\n   检查 app.dependencies...")
            for name, dep in app.dependencies.items():
                print(f"   {name}: {dep}")
                
except Exception as e:
    print(f"   错误: {e}")
    import traceback
    traceback.print_exc()

print("\n5. 检查 LocalState.load 方法...")
from evidently.ui.service.storage.local.base import LocalState
import inspect
print(f"   LocalState.load 源码:")
print(inspect.getsource(LocalState.load))

print("\n6. 检查 LocalState.reload 方法...")
print(f"   LocalState.reload 源码:")
print(inspect.getsource(LocalState.reload))

print("\n7. 检查 JsonFileProjectMetadataStorage.list_projects 方法...")
from evidently.ui.service.storage.local.base import JsonFileProjectMetadataStorage
print(f"   JsonFileProjectMetadataStorage.list_projects 源码:")
try:
    print(inspect.getsource(JsonFileProjectMetadataStorage.list_projects))
except Exception as e:
    print(f"   无法获取源码: {e}")

print("\n8. 检查 ProjectManager.list_projects 方法...")
from evidently.ui.service.managers.projects import ProjectManager
print(f"   ProjectManager.list_projects 源码:")
print(inspect.getsource(ProjectManager.list_projects))

print("\n=== 诊断完成 ===")
