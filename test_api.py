import requests

print('测试 /api/version...')
try:
    response = requests.get('http://127.0.0.1:8000/api/version', timeout=5)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.text}')
except Exception as e:
    print(f'错误: {e}')

print()
print('测试 /api/projects...')
try:
    response = requests.get('http://127.0.0.1:8000/api/projects', timeout=10)
    print(f'状态码: {response.status_code}')
    if response.status_code == 200:
        projects = response.json()
        print(f'项目数量: {len(projects)}')
        for p in projects:
            name = p.get('name', 'Unknown')
            project_id = p.get('id', 'Unknown')
            print(f'  - {name} ({project_id})')
    else:
        print(f'响应: {response.text}')
except Exception as e:
    print(f'错误: {e}')

print()
print('测试 /api/v2/projects...')
try:
    response = requests.get('http://127.0.0.1:8000/api/v2/projects', timeout=10)
    print(f'状态码: {response.status_code}')
    if response.status_code == 200:
        projects = response.json()
        print(f'项目数量: {len(projects)}')
    else:
        print(f'响应: {response.text}')
except Exception as e:
    print(f'错误: {e}')
