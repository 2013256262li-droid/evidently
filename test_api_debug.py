import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import asyncio
from evidently.ui.service.components.storage import LocalStorageComponent
from evidently.ui.service.components.security import NoSecurityComponent
from evidently.ui.service.components.telemetry import TelemetryComponent
from evidently.ui.service.storage.common import NoopAuthManager
from evidently.ui.service.type_aliases import ZERO_UUID

print("=== 测试 1: 直接测试 create_local_project_manager ===")
from evidently.ui.service.storage.local import create_local_project_manager
try:
    project_manager = create_local_project_manager('workspace', False, NoopAuthManager())
    print(f"create_local_project_manager 成功")
    
    projects = asyncio.run(project_manager.list_projects(ZERO_UUID, None, None))
    print(f"list_projects 返回 {len(projects)} 个项目")
    for p in projects:
        print(f"  - 项目: {p.name}, ID: {p.id}, created_at: {p.created_at}")
except Exception as e:
    print(f"create_local_project_manager 失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=== 测试 2: 测试 LocalStorageComponent.project_manager_provider ===")
try:
    storage = LocalStorageComponent()
    storage.path = 'workspace'
    storage.autorefresh = False
    
    factory = storage.project_manager_provider()
    print(f"project_manager_provider 类型: {type(factory)}")
    
    project_manager = asyncio.run(factory())
    print(f"project_manager_provider() 成功")
    
    projects = asyncio.run(project_manager.list_projects(ZERO_UUID, None, None))
    print(f"list_projects 返回 {len(projects)} 个项目")
except Exception as e:
    print(f"project_manager_provider 失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=== 测试 3: 测试 TelemetryComponent.get_event_logger ===")
try:
    telemetry = TelemetryComponent()
    telemetry.enabled = False
    
    log_event = telemetry.get_event_logger()
    print(f"log_event 类型: {type(log_event)}")
    
    log_event("test_event", test_count=1)
    print(f"log_event 调用成功")
except Exception as e:
    print(f"log_event 失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=== 测试 4: 测试 NoSecurityComponent.get_user_id ===")
try:
    from evidently.ui.service.components.security import get_user_id
    
    user_id = asyncio.run(get_user_id())
    print(f"get_user_id 返回: {user_id}")
    print(f"user_id 类型: {type(user_id)}")
except Exception as e:
    print(f"get_user_id 失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=== 测试 5: 完整模拟 list_projects 调用 ===")
try:
    from evidently.ui.service.storage.local import create_local_project_manager
    from evidently.ui.service.components.security import get_user_id
    
    project_manager = create_local_project_manager('workspace', False, NoopAuthManager())
    
    telemetry = TelemetryComponent()
    telemetry.enabled = False
    log_event = telemetry.get_event_logger()
    
    user_id = asyncio.run(get_user_id())
    
    print(f"user_id: {user_id}")
    print(f"log_event: {log_event}")
    print(f"project_manager: {project_manager}")
    
    projects = asyncio.run(project_manager.list_projects(user_id, None, None))
    print(f"list_projects 返回 {len(projects)} 个项目")
    
    log_event("list_projects", project_count=len(projects))
    print(f"log_event 调用成功")
    
    print()
    print("=== 测试项目序列化 ===")
    for p in projects:
        print(f"  项目: {p.name}")
        try:
            from evidently._pydantic_compat import BaseModel
            if isinstance(p, BaseModel):
                d = p.model_dump()
                print(f"    model_dump(): {list(d.keys())}")
        except Exception as e:
            print(f"    序列化错误: {e}")
            import traceback
            traceback.print_exc()

except Exception as e:
    print(f"完整模拟失败: {e}")
    import traceback
    traceback.print_exc()

print()
print("=== 测试 6: 测试服务启动和完整依赖链 ===")
try:
    print("测试完整服务依赖链...")
    
    from evidently.ui.service.config import AppConfig, ConfigContext
    from evidently.ui.service.local_service import LocalConfig, LocalStorageComponent, LocalServiceComponent
    from evidently.ui.service.components.base import AppBuilder
    from evidently.ui.service.components.security import NoSecurityComponent
    
    config = LocalConfig()
    config.storage.path = 'workspace'
    config.storage.autorefresh = False
    
    ctx = ConfigContext(config)
    
    from evidently.ui.service.components.base import ComponentContext
    
    builder = AppBuilder()
    
    config.service.apply(ctx, builder)
    config.storage.apply(ctx, builder)
    config.security.apply(ctx, builder)
    config.telemetry.apply(ctx, builder)
    
    print(f"dependencies: {list(builder.dependencies.keys())}")
    
    deps = builder.dependencies
    print(f"依赖数量: {len(deps)}")
    for name, dep in deps.items():
        print(f"  - {name}: {dep}")
    
except Exception as e:
    print(f"依赖链测试失败: {e}")
    import traceback
    traceback.print_exc()
