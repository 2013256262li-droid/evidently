import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import asyncio
import json

print("=== 测试完整的服务启动流程 ===\n")

from evidently.ui.service.app import create_app, get_config

print("1. 创建配置...")
config = get_config(host='127.0.0.1', port=8000, workspace='workspace')
print(f"   storage path: {config.storage.path}")
print(f"   storage type: {type(config.storage)}")

print("\n2. 创建应用...")
try:
    app = create_app(config)
    print(f"   应用创建成功: {type(app)}")
    print(f"   路由数量: {len(app.routes)}")
except Exception as e:
    print(f"   应用创建失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n3. 测试依赖注入...")
from litestar.testing import TestClient

print("\n4. 测试 API 端点...")
with TestClient(app) as client:
    print("\n   测试 /api/version...")
    try:
        response = client.get('/api/version')
        print(f"      状态码: {response.status_code}")
        print(f"      响应: {response.json()}")
    except Exception as e:
        print(f"      错误: {e}")
        import traceback
        traceback.print_exc()

    print("\n   测试 /api/projects...")
    try:
        response = client.get('/api/projects')
        print(f"      状态码: {response.status_code}")
        if response.status_code == 500:
            print(f"      错误响应: {response.text}")
            print(f"      响应头: {dict(response.headers)}")
        else:
            print(f"      响应: {response.json()}")
    except Exception as e:
        print(f"      错误: {e}")
        import traceback
        traceback.print_exc()

    print("\n   测试 /api/v2/projects...")
    try:
        response = client.get('/api/v2/projects')
        print(f"      状态码: {response.status_code}")
        if response.status_code == 500:
            print(f"      错误响应: {response.text}")
        else:
            print(f"      响应: {response.json()}")
    except Exception as e:
        print(f"      错误: {e}")
        import traceback
        traceback.print_exc()

print("\n5. 直接测试项目列表（绕过 API）...")
from evidently.ui.service.storage.local import create_local_project_manager
from evidently.ui.service.storage.common import NoopAuthManager
from evidently.ui.service.type_aliases import ZERO_UUID

project_manager = create_local_project_manager('workspace', False, NoopAuthManager())
print(f"   project_manager 类型: {type(project_manager)}")

projects = asyncio.run(project_manager.list_projects(ZERO_UUID, None, None))
print(f"   项目数量: {len(projects)}")

for p in projects:
    print(f"\n   项目: {p.name}")
    print(f"      ID: {p.id}")
    print(f"      ID 类型: {type(p.id)}")
    print(f"      created_at: {p.created_at}")
    print(f"      created_at 类型: {type(p.created_at)}")
    
    print("\n      测试序列化...")
    try:
        from evidently._pydantic_compat import BaseModel
        if isinstance(p, BaseModel):
            try:
                d = p.dict()
                print(f"      dict(): {list(d.keys())}")
            except Exception as e:
                print(f"      dict() 错误: {e}")
            
            try:
                json_str = p.json()
                print(f"      json(): 成功 ({len(json_str)} 字符)")
            except Exception as e:
                print(f"      json() 错误: {e}")
    except Exception as e:
        print(f"      序列化检查错误: {e}")

print("\n=== 测试完成 ===")
