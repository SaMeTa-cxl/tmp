#!/usr/bin/env python3
"""
检查 API 服务器连接状态

使用方法:
    python scripts/check_api_server.py
    python scripts/check_api_server.py --host 192.168.1.100 --port 8000
"""

import argparse
import sys

try:
    import requests
except ImportError:
    print("错误: 需要安装 requests 库")
    print("请运行: pip install requests")
    sys.exit(1)


def check_server(host: str = "127.0.0.1", port: int = 8000):
    """检查服务器连接状态"""
    base_url = f"http://{host}:{port}"
    
    print(f"\n{'='*60}")
    print(f"检查 API 服务器连接")
    print(f"{'='*60}")
    print(f"服务器地址: {base_url}")
    print()
    
    # 测试根路径
    print("1. 测试根路径 (GET /)...")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✓ 根路径访问成功")
            print(f"   响应: {response.json()}")
        else:
            print(f"   ✗ 根路径返回异常状态码")
    except requests.exceptions.ConnectionError:
        print(f"   ✗ 无法连接到服务器")
        print(f"   可能原因:")
        print(f"     - 服务器未启动")
        print(f"     - IP 地址或端口不正确")
        print(f"     - 防火墙阻止了连接")
        return False
    except requests.exceptions.Timeout:
        print(f"   ✗ 连接超时")
        return False
    except Exception as e:
        print(f"   ✗ 错误: {e}")
        return False
    
    print()
    
    # 测试健康检查端点
    print("2. 测试健康检查 (GET /health)...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ 健康检查成功")
            print(f"   状态: {data.get('status', 'unknown')}")
        else:
            print(f"   ✗ 健康检查返回异常状态码")
    except Exception as e:
        print(f"   ✗ 错误: {e}")
    
    print()
    
    # 测试 API 文档
    print("3. 测试 API 文档 (GET /docs)...")
    try:
        response = requests.get(f"{base_url}/docs", timeout=5)
        print(f"   状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✓ API 文档可访问")
            print(f"   文档地址: {base_url}/docs")
        else:
            print(f"   ✗ API 文档不可访问")
    except Exception as e:
        print(f"   ✗ 错误: {e}")
    
    print()
    
    # 测试主要端点
    print("4. 测试主要端点 (POST /pipeline/pcb-extraction)...")
    endpoint_url = f"{base_url}/pipeline/pcb-extraction"
    print(f"   端点 URL: {endpoint_url}")
    
    # 发送一个测试请求（使用无效数据，期望得到验证错误而不是 404）
    test_payload = {
        "task_id": "test_connection",
        "task_name": "test",
        "file_list": []
    }
    
    try:
        response = requests.post(endpoint_url, json=test_payload, timeout=5)
        print(f"   状态码: {response.status_code}")
        
        if response.status_code == 404:
            print(f"   ✗ 端点不存在 (404)")
            print(f"   可能原因:")
            print(f"     - 端点路径错误")
            print(f"     - FastAPI 应用未正确启动")
            print(f"     - 路由未注册")
            return False
        elif response.status_code in [200, 400, 422]:
            print(f"   ✓ 端点存在（状态码 {response.status_code} 表示端点正常）")
            if response.status_code == 400 or response.status_code == 422:
                data = response.json()
                print(f"   验证错误（预期）: {data.get('detail', '')}")
        else:
            print(f"   ? 未知状态码: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"   ✗ 无法连接到端点")
        return False
    except Exception as e:
        print(f"   ✗ 错误: {e}")
        return False
    
    print()
    print(f"{'='*60}")
    print(f"✓ 服务器连接检查完成")
    print(f"{'='*60}")
    return True


def main():
    parser = argparse.ArgumentParser(description="检查 API 服务器连接状态")
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="服务器主机地址 (默认: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="服务器端口 (默认: 8000)"
    )
    
    args = parser.parse_args()
    
    success = check_server(args.host, args.port)
    
    if not success:
        print("\n建议:")
        print("1. 检查服务器是否正在运行:")
        print("   uvicorn main:app --host 0.0.0.0 --port 8000")
        print("2. 检查 IP 地址和端口是否正确")
        print("3. 检查防火墙设置")
        print("4. 查看服务器日志以获取更多信息")
        sys.exit(1)
    else:
        print("\n服务器连接正常！")
        sys.exit(0)


if __name__ == "__main__":
    main()

