import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from evidently.ui.service.app import create_app, get_config
from litestar.testing import TestClient
from evidently.ui.service.storage.local import create_local_project_manager
from evidently.ui.service.storage.common import NoopAuthManager
from evidently.ui.service.type_aliases import ZERO_UUID
import asyncio

print("=== 测试对比 ===\n")

print("1. 直接调用 create_local_project_manager...")
pm = create_local_project_manager('workspace', False, NoopAuthManager())
projects = asyncio.run(pm.list_projects(ZERO_UUID, None, None))
print(f"   项目数量: {len(projects)}")
for p in projects:
    print(f"   - {p.name}")

print("\n2. 通过 TestClient 测试...")
config = get_config(workspace='workspace')
app = create_app(config)

with TestClient(app) as client:
    print("   测试 /api/version...")
    resp = client.get('/api/version')
    print(f"   状态码: {resp.status_code}")
    
    print("\n   测试 /api/projects...")
    resp = client.get('/api/projects')
    print(f"   状态码: {resp.status_code}")
    print(f"   响应: {resp.text}")

print("\n3. 检查依赖差异...")
print("   直接调用: 使用 create_local_project_manager('workspace', False, NoopAuthManager())")
print("   通过依赖: LocalStorageComponent.project_manager_provider()")

from evidently.ui.service.components.storage import LocalStorageComponent
storage = LocalStorageComponent()
storage.path = 'workspace'
storage.autorefresh = False

print(f"\n   LocalStorageComponent.path: {storage.path}")
print(f"   LocalStorageComponent.autorefresh: {storage.autorefresh}")

print("\n4. 检查 LocalStateComponent 是否被使用...")
from evidently.ui.service.components.local_storage import LocalStateComponent, JsonMetadataComponent, InmemoryDataComponent

print(f"   LocalStateComponent.__section__: {LocalStateComponent.__section__}")
print(f"   JsonMetadataComponent.__section__: {JsonMetadataComponent.Config.type_alias}")
print(f"   InmemoryDataComponent.Config.type_alias: {InmemoryDataComponent.Config.type_alias}")

print("\n=== 完成 ===")
