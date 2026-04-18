import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=== 诊断 API 500 错误 ===\n")

print("1. 检查当前代码状态...")

from evidently.ui.service.components.local_storage import LocalStateComponent
print(f"   LocalStateComponent.dependency_factory: {LocalStateComponent.dependency_factory}")

import inspect
source = inspect.getsource(LocalStateComponent.dependency_factory)
print(f"   dependency_factory 源码:\n{source}")

print("\n2. 检查 LocalStorageComponent...")
from evidently.ui.service.components.storage import LocalStorageComponent
print(f"   LocalStorageComponent: {LocalStorageComponent}")

print("\n3. 测试完整的应用创建流程...")
from evidently.ui.service.app import create_app, get_config

config = get_config(host='127.0.0.1', port=8000, workspace='workspace')
print(f"   config.storage: {config.storage}")
print(f"   config.storage.path: {config.storage.path}")

print("\n4. 检查 config 的所有组件...")
print(f"   config.security: {config.security}")
print(f"   config.service: {config.service}")
print(f"   config.telemetry: {config.telemetry}")
print(f"   config.dashboard: {config.dashboard}")
print(f"   config.datasets: {config.datasets}")
print(f"   config.tracing: {config.tracing}")

print("\n5. 创建应用...")
app = create_app(config)
print(f"   应用创建成功: {app}")
print(f"   路由数量: {len(app.routes)}")

print("\n6. 检查应用的依赖...")
print(f"   app.dependencies: {list(app.dependencies.keys()) if hasattr(app, 'dependencies') else 'N/A'}")

print("\n7. 测试依赖注入...")
from litestar.testing import TestClient

print("\n8. 用 TestClient 测试 API...")
with TestClient(app) as client:
    print("\n   测试 /api/version...")
    response = client.get('/api/version')
    print(f"      状态码: {response.status_code}")
    print(f"      响应: {response.json()}")

    print("\n   测试 /api/projects...")
    response = client.get('/api/projects')
    print(f"      状态码: {response.status_code}")
    if response.status_code == 200:
        projects = response.json()
        print(f"      项目数量: {len(projects)}")
        for p in projects:
            print(f"         - {p.get('name')}")
    else:
        print(f"      响应: {response.text}")

    print("\n   测试 /api/v2/projects...")
    response = client.get('/api/v2/projects')
    print(f"      状态码: {response.status_code}")
    if response.status_code == 200:
        projects = response.json()
        print(f"      项目数量: {len(projects)}")
    else:
        print(f"      响应: {response.text}")

print("\n9. 检查是否有 __pycache__ 缓存...")
import importlib.util
spec = importlib.util.find_spec('evidently.ui.service.components.local_storage')
if spec and spec.origin:
    print(f"   模块源文件: {spec.origin}")
    cached = spec.cached
    print(f"   缓存文件: {cached}")
    if cached and os.path.exists(cached):
        mtime_cached = os.path.getmtime(cached)
        mtime_origin = os.path.getmtime(spec.origin)
        print(f"   缓存文件修改时间: {mtime_cached}")
        print(f"   源文件修改时间: {mtime_origin}")
        if mtime_cached < mtime_origin:
            print("   警告: 缓存文件比源文件旧!")

print("\n=== 诊断完成 ===")
