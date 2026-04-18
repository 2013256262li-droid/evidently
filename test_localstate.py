import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=== 详细诊断 LocalStateComponent 问题 ===\n")

print("1. 检查 LocalStateComponent 的定义...")
from evidently.ui.service.components.local_storage import LocalStateComponent
print(f"   LocalStateComponent: {LocalStateComponent}")
print(f"   LocalStateComponent.__section__: {LocalStateComponent.__section__}")
print(f"   LocalStateComponent.dependency_name: {LocalStateComponent.dependency_name}")
print(f"   LocalStateComponent.path 默认值: {getattr(LocalStateComponent, 'path', '无默认值')}")

print("\n2. 检查 LocalStorageComponent 的定义...")
from evidently.ui.service.components.storage import LocalStorageComponent
print(f"   LocalStorageComponent: {LocalStorageComponent}")
print(f"   LocalStorageComponent.Config.type_alias: {LocalStorageComponent.Config.type_alias}")

print("\n3. 检查 LocalConfig 的定义...")
from evidently.ui.service.local_service import LocalConfig
print(f"   LocalConfig 字段: {[f for f in dir(LocalConfig) if not f.startswith('_')]}")

print("\n4. 检查 FactoryComponent 的 get_dependencies 方法...")
from evidently.ui.service.components.base import FactoryComponent
import inspect
print(f"   FactoryComponent.get_dependencies 源码:")
print(inspect.getsource(FactoryComponent.get_dependencies))

print("\n5. 检查 Component.get_dependencies 方法...")
from evidently.ui.service.components.base import Component
print(f"   Component.get_dependencies 源码:")
print(inspect.getsource(Component.get_dependencies))

print("\n6. 检查 LocalStorageComponent 是否继承自 FactoryComponent...")
print(f"   LocalStorageComponent 继承链: {LocalStorageComponent.__mro__}")

print("\n7. 检查 LocalStateComponent 是否继承自 FactoryComponent...")
print(f"   LocalStateComponent 继承链: {LocalStateComponent.__mro__}")

print("\n8. 测试创建 LocalConfig 并检查组件...")
from evidently.ui.service.app import get_config
config = get_config(workspace='workspace')
print(f"   config: {config}")
print(f"   config.storage: {config.storage}")
print(f"   config.storage.path: {config.storage.path}")

print("\n9. 检查 config 上下文...")
with config.context() as ctx:
    print(f"   ctx: {ctx}")
    print(f"   ctx 类型: {type(ctx)}")
    
    print(f"\n   检查 ctx.get_component(LocalStateComponent)...")
    try:
        from evidently.ui.service.components.local_storage import LocalStateComponent
        component = ctx.get_component(LocalStateComponent, required=False)
        print(f"   LocalStateComponent: {component}")
    except Exception as e:
        print(f"   错误: {e}")
    
    print(f"\n   检查 ctx.get_component(JsonMetadataComponent)...")
    try:
        from evidently.ui.service.components.local_storage import JsonMetadataComponent
        component = ctx.get_component(JsonMetadataComponent, required=False)
        print(f"   JsonMetadataComponent: {component}")
    except Exception as e:
        print(f"   错误: {e}")

print("\n10. 检查 LocalStorageComponent.get_dependencies...")
print(f"    LocalStorageComponent.get_dependencies: {LocalStorageComponent.get_dependencies}")
print(f"    源码:")
try:
    print(inspect.getsource(LocalStorageComponent.get_dependencies))
except Exception as e:
    print(f"    无法获取源码: {e}")

print("\n11. 检查 StorageComponent.get_dependencies...")
from evidently.ui.service.components.storage import StorageComponent
print(f"    StorageComponent.get_dependencies 源码:")
print(inspect.getsource(StorageComponent.get_dependencies))

print("\n=== 诊断完成 ===")
