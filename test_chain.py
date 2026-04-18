import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src')

print("=== 测试依赖注入链 ===\n")

print("1. 测试直接调用...")
from evidently.ui.service.storage.local import create_local_project_manager
from evidently.ui.service.storage.common import NoopAuthManager
from evidently.ui.service.type_aliases import ZERO_UUID
import asyncio

project_manager = create_local_project_manager('workspace', False, NoopAuthManager())
projects = asyncio.run(project_manager.list_projects(ZERO_UUID, None, None))
print(f"   直接调用成功，项目数量: {len(projects)}")

print("\n2. 测试通过依赖注入...")
from evidently.ui.service.app import create_app, get_config
from litestar.testing import TestClient

config = get_config(workspace='workspace')
app = create_app(config)

print(f"   应用创建成功")

print("\n3. 测试手动解析依赖...")
from litestar.di import Provide

print(f"   app.dependencies: {list(app.dependencies.keys())}")

print("\n4. 测试手动调用 list_projects 端点...")

from evidently.ui.service.api.projects import list_projects
import inspect
print(f"   list_projects 签名: {inspect.signature(list_projects)}")
print(f"   list_projects 源码:")
print(inspect.getsource(list_projects))

print("\n5. 测试直接调用 list_projects 函数...")
from evidently.ui.service.components.security import get_user_id
from evidently.ui.service.components.telemetry import TelemetryComponent

user_id = asyncio.run(get_user_id())
print(f"   user_id: {user_id}")

telemetry = TelemetryComponent()
telemetry.enabled = False
log_event = telemetry.get_event_logger()
print(f"   log_event: {log_event}")

print("\n6. 测试手动创建 project_manager 依赖...")
from evidently.ui.service.components.storage import LocalStorageComponent

storage = LocalStorageComponent()
storage.path = 'workspace'
storage.autorefresh = False

factory = storage.project_manager_provider()
print(f"   factory: {factory}")

project_manager_from_dep = asyncio.run(factory())
print(f"   project_manager_from_dep: {project_manager_from_dep}")

projects_from_dep = asyncio.run(project_manager_from_dep.list_projects(user_id, None, None))
print(f"   项目数量: {len(projects_from_dep)}")

print("\n7. 测试 log_event 调用...")
try:
    log_event("list_projects", project_count=len(projects_from_dep))
    print(f"   log_event 调用成功")
except Exception as e:
    print(f"   log_event 调用失败: {e}")
    import traceback
    traceback.print_exc()

print("\n8. 测试完整的 list_projects 调用...")
try:
    projects_final = asyncio.run(list_projects(
        project_manager=project_manager_from_dep,
        log_event=log_event,
        user_id=user_id,
        team_id=None,
        org_id=None,
    ))
    print(f"   list_projects 调用成功，项目数量: {len(projects_final)}")
    for p in projects_final:
        print(f"   - {p.name}")
except Exception as e:
    print(f"   list_projects 调用失败: {e}")
    import traceback
    traceback.print_exc()

print("\n9. 测试项目序列化...")
try:
    import json
    for p in projects_final:
        print(f"   项目: {p.name}")
        try:
            d = p.dict()
            print(f"   dict(): {list(d.keys())}")
            json_str = json.dumps(d, default=str)
            print(f"   json: {json_str[:100]}...")
        except Exception as e:
            print(f"   序列化失败: {e}")
            import traceback
            traceback.print_exc()
except Exception as e:
    print(f"   错误: {e}")

print("\n=== 测试完成 ===")
