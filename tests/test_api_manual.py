#!/usr/bin/env python3
"""
手动 API 测试脚本

不使用 pytest，直接发送 HTTP 请求测试 FastAPI 端点。

使用方法:
    python tests/test_api_manual.py
    
或者指定服务器地址:
    python tests/test_api_manual.py --host 127.0.0.1 --port 8000
"""

import argparse
import json
import sys
import time
from typing import Dict, Any, Optional

try:
    import requests
except ImportError:
    print("错误: 需要安装 requests 库")
    print("请运行: pip install requests")
    sys.exit(1)


class APITester:
    """API 测试类"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        """
        初始化测试器
        
        Args:
            base_url: API 服务器的基础 URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        self.test_results = []
    
    def _print_test(self, name: str):
        """打印测试名称"""
        print(f"\n{'='*60}")
        print(f"测试: {name}")
        print(f"{'='*60}")
    
    def _print_success(self, message: str):
        """打印成功消息"""
        print(f"✓ {message}")
    
    def _print_error(self, message: str):
        """打印错误消息"""
        print(f"✗ {message}")
    
    def _print_response(self, response: requests.Response):
        """打印响应信息"""
        print(f"请求 URL: {response.url}")
        print(f"状态码: {response.status_code}")
        try:
            data = response.json()
            print(f"响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return data
        except ValueError:
            print(f"响应文本: {response.text}")
            return None
    
    def check_server_connection(self) -> bool:
        """检查服务器连接"""
        print(f"\n检查服务器连接: {self.base_url}")
        try:
            # 先测试根路径
            response = self.session.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                print(f"✓ 服务器连接成功: {self.base_url}")
                return True
            else:
                print(f"✗ 服务器响应异常: 状态码 {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print(f"✗ 无法连接到服务器: {self.base_url}")
            print(f"  请确保 FastAPI 服务正在运行")
            print(f"  可以使用以下命令启动: uvicorn main:app --host 0.0.0.0 --port 8000")
            return False
        except requests.exceptions.Timeout:
            print(f"✗ 连接超时: {self.base_url}")
            return False
        except Exception as e:
            print(f"✗ 连接错误: {e}")
            return False
    
    def test_root(self) -> bool:
        """测试根路径"""
        self._print_test("根路径 (GET /)")
        try:
            response = self.session.get(f"{self.base_url}/")
            self._print_response(response)
            
            if response.status_code == 200:
                self._print_success("根路径访问成功")
                return True
            else:
                self._print_error(f"根路径返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"根路径测试失败: {e}")
            return False
    
    def test_health(self) -> bool:
        """测试健康检查端点"""
        self._print_test("健康检查 (GET /health)")
        try:
            response = self.session.get(f"{self.base_url}/health")
            data = self._print_response(response)
            
            if response.status_code == 200:
                if data and data.get("status") == "healthy":
                    self._print_success("健康检查通过")
                    return True
                else:
                    self._print_error("健康检查响应格式不正确")
                    return False
            else:
                self._print_error(f"健康检查返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"健康检查测试失败: {e}")
            return False
    
    def test_metrics(self) -> bool:
        """测试指标端点"""
        self._print_test("获取指标 (GET /metrics)")
        try:
            response = self.session.get(f"{self.base_url}/metrics")
            data = self._print_response(response)
            
            if response.status_code == 200:
                self._print_success("获取指标成功")
                return True
            else:
                self._print_error(f"获取指标返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"获取指标测试失败: {e}")
            return False
    
    def test_reset_metrics(self) -> bool:
        """测试重置指标端点"""
        self._print_test("重置指标 (POST /metrics/reset)")
        try:
            response = self.session.post(f"{self.base_url}/metrics/reset")
            data = self._print_response(response)
            
            if response.status_code == 200:
                if data and "message" in data:
                    self._print_success("重置指标成功")
                    return True
                else:
                    self._print_error("重置指标响应格式不正确")
                    return False
            else:
                self._print_error(f"重置指标返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"重置指标测试失败: {e}")
            return False
    
    def test_create_extraction_task(
        self,
        task_id: str,
        task_name: str,
        file_list: list[str],
        parameter_list: Optional[list[Dict[str, str]]] = None,
        use_all: bool = False
    ) -> Optional[str]:
        """
        测试创建提取任务
        
        Args:
            task_id: 任务 ID
            task_name: 任务名称
            file_list: 文件列表（MinIO 路径）
            parameter_list: 参数列表，每个元素包含 "name" 键（当 use_all=False 时使用）
            use_all: 如果为 True，使用所有注册的参数，忽略 parameter_list
            
        Returns:
            如果成功，返回任务 ID；否则返回 None
        """
        self._print_test(f"创建提取任务 (POST /pipeline/pcb-extraction)")
        
        payload = {
            "task_id": task_id,
            "task_name": task_name,
            "file_list": file_list,
        }
        
        if use_all:
            payload["all"] = True
            print("使用所有注册的参数")
        else:
            if parameter_list is None:
                parameter_list = []
            payload["parameter_list"] = parameter_list
        
        print(f"请求载荷: {json.dumps(payload, indent=2, ensure_ascii=False)}")
        
        endpoint_url = f"{self.base_url}/pipeline/pcb-extraction"
        print(f"请求 URL: {endpoint_url}")
        
        try:
            response = self.session.post(
                endpoint_url,
                json=payload,
                timeout=30
            )
            data = self._print_response(response)
            
            if response.status_code == 200:
                if data and data.get("task_id") == task_id:
                    self._print_success(f"任务创建成功: {task_id}")
                    return task_id
                else:
                    self._print_error("任务创建响应格式不正确")
                    return None
            else:
                self._print_error(f"任务创建返回状态码 {response.status_code}")
                if data and "detail" in data:
                    self._print_error(f"错误详情: {data['detail']}")
                return None
        except Exception as e:
            self._print_error(f"任务创建测试失败: {e}")
            return None
    
    def test_get_task_status(self, task_id: str) -> bool:
        """测试获取任务状态"""
        self._print_test(f"获取任务状态 (GET /tasks/{task_id})")
        try:
            response = self.session.get(f"{self.base_url}/tasks/{task_id}")
            data = self._print_response(response)
            
            if response.status_code == 200:
                if data and data.get("task_id") == task_id:
                    status = data.get("status", "unknown")
                    progress = data.get("progress", 0)
                    self._print_success(
                        f"获取任务状态成功: status={status}, progress={progress}%"
                    )
                    return True
                else:
                    self._print_error("获取任务状态响应格式不正确")
                    return False
            elif response.status_code == 404:
                self._print_error(f"任务不存在: {task_id}")
                return False
            else:
                self._print_error(f"获取任务状态返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"获取任务状态测试失败: {e}")
            return False
    
    def test_get_task_result(self, task_id: str) -> bool:
        """测试获取任务结果"""
        self._print_test(f"获取任务结果 (GET /tasks/{task_id}/result)")
        try:
            response = self.session.get(f"{self.base_url}/tasks/{task_id}/result")
            data = self._print_response(response)
            
            if response.status_code == 200:
                if data and "task_name" in data:
                    self._print_success("获取任务结果成功")
                    return True
                else:
                    self._print_error("获取任务结果响应格式不正确")
                    return False
            elif response.status_code == 404:
                self._print_error(f"任务不存在: {task_id}")
                return False
            elif response.status_code == 202:
                self._print_success("任务仍在处理中（这是正常的）")
                return True
            else:
                self._print_error(f"获取任务结果返回状态码 {response.status_code}")
                return False
        except Exception as e:
            self._print_error(f"获取任务结果测试失败: {e}")
            return False
    
    def test_invalid_request(self) -> bool:
        """测试无效请求（验证错误处理）"""
        self._print_test("测试无效请求（错误处理）")
        
        # 测试缺少必需字段的请求
        invalid_payloads = [
            {},  # 空载荷
            {"task_id": "test"},  # 缺少其他字段
            {"task_id": "test", "task_name": "test"},  # 缺少 file_list
            {"task_id": "test", "task_name": "test", "file_list": []},  # 空 file_list
            {
                "task_id": "test",
                "task_name": "test",
                "file_list": ["test.md"],
                "parameter_list": []  # 空 parameter_list
            },
            {
                "task_id": "test",
                "task_name": "test",
                "file_list": ["test.md"],
                "parameter_list": [{"invalid": "key"}]  # 缺少 name 键
            },
        ]
        
        success_count = 0
        for i, payload in enumerate(invalid_payloads, 1):
            print(f"\n测试无效载荷 #{i}:")
            print(f"载荷: {json.dumps(payload, indent=2, ensure_ascii=False)}")
            try:
                response = self.session.post(
                    f"{self.base_url}/pipeline/pcb-extraction",
                    json=payload
                )
                
                if response.status_code in [400, 422]:  # 期望的错误状态码
                    self._print_success(f"正确拒绝了无效请求 (状态码: {response.status_code})")
                    success_count += 1
                else:
                    self._print_error(
                        f"应该返回 400 或 422，但返回了 {response.status_code}"
                    )
            except Exception as e:
                self._print_error(f"测试无效请求失败: {e}")
        
        if success_count == len(invalid_payloads):
            self._print_success("所有无效请求都被正确拒绝")
            return True
        else:
            self._print_error(f"只有 {success_count}/{len(invalid_payloads)} 个无效请求被正确拒绝")
            return False
    
    def wait_for_task_completion(
        self,
        task_id: str,
        max_wait_time: int = 300,
        check_interval: int = 2
    ) -> bool:
        """
        等待任务完成
        
        Args:
            task_id: 任务 ID
            max_wait_time: 最大等待时间（秒）
            check_interval: 检查间隔（秒）
            
        Returns:
            如果任务完成返回 True，超时返回 False
        """
        print(f"\n等待任务完成: {task_id}")
        print(f"最大等待时间: {max_wait_time} 秒，检查间隔: {check_interval} 秒")
        
        start_time = time.time()
        while time.time() - start_time < max_wait_time:
            try:
                response = self.session.get(f"{self.base_url}/tasks/{task_id}")
                if response.status_code == 200:
                    data = response.json()
                    status = data.get("status", "unknown")
                    progress = data.get("progress", 0)
                    
                    print(f"  状态: {status}, 进度: {progress}%", end='\r')
                    
                    if status in ["completed", "failed"]:
                        print()  # 换行
                        if status == "completed":
                            self._print_success(f"任务完成: {task_id}")
                            return True
                        else:
                            error = data.get("error", "未知错误")
                            self._print_error(f"任务失败: {error}")
                            return False
                
                time.sleep(check_interval)
            except Exception as e:
                self._print_error(f"检查任务状态时出错: {e}")
                return False
        
        print()  # 换行
        self._print_error(f"任务超时: {task_id} (等待了 {max_wait_time} 秒)")
        return False
    
    def run_all_tests(
        self,
        wait_for_completion: bool = False,
        file_list: Optional[list[str]] = None,
        parameter_list: Optional[list[Dict[str, str]]] = None,
        task_name: Optional[str] = None,
        use_all: bool = False,
    ) -> Dict[str, bool]:
        """
        运行所有测试
        
        Args:
            wait_for_completion: 是否等待任务完成
            file_list: 文件列表（MinIO 路径），如果为 None 则使用默认值
            parameter_list: 参数列表，如果为 None 则使用默认值（当 use_all=False 时）
            task_name: 任务名称，如果为 None 则使用默认值
            use_all: 如果为 True，使用所有注册的参数
            
        Returns:
            测试结果字典
        """
        print("="*60)
        print("开始 API 测试")
        print("="*60)
        print(f"服务器地址: {self.base_url}")
        
        # 首先检查服务器连接
        if not self.check_server_connection():
            print("\n⚠️  警告: 无法连接到服务器，测试可能失败")
            print("请检查:")
            print(f"  1. 服务器是否在运行 (默认: {self.base_url})")
            print(f"  2. IP 地址和端口是否正确")
            print(f"  3. 防火墙是否阻止了连接")
            print("\n如果服务器在不同的地址，请使用:")
            print("  python tests/test_api_manual.py --host <IP> --port <PORT>")
            response = input("\n是否继续测试? (y/n): ")
            if response.lower() != 'y':
                return
        
        results = {}
        
        # 基础端点测试
        results["root"] = self.test_root()
        results["health"] = self.test_health()
        results["metrics"] = self.test_metrics()
        results["reset_metrics"] = self.test_reset_metrics()
        
        # 错误处理测试
        results["invalid_request"] = self.test_invalid_request()
        
        # 创建提取任务测试
        task_id = f"manual_test_{int(time.time())}"
        task_name = task_name or "manual_test"
        file_list = file_list or ["test/bucket/sample.md"]  # 默认 MinIO 路径
        
        if use_all:
            parameter_list = None  # 当 use_all=True 时，不需要 parameter_list
        else:
            parameter_list = parameter_list or [{"name": "Layer"}]  # 默认参数名称
        
        task_id_result = self.test_create_extraction_task(
            task_id=task_id,
            task_name=task_name,
            file_list=file_list,
            parameter_list=parameter_list,
            use_all=use_all
        )
        
        results["create_task"] = task_id_result is not None
        
        if task_id_result:
            # 获取任务状态
            results["get_task_status"] = self.test_get_task_status(task_id)
            
            # 获取任务结果（可能还在处理中）
            results["get_task_result"] = self.test_get_task_result(task_id)
            
            # 如果需要，等待任务完成
            if wait_for_completion:
                results["task_completion"] = self.wait_for_task_completion(task_id)
                if results["task_completion"]:
                    # 再次获取结果
                    results["get_final_result"] = self.test_get_task_result(task_id)
        
        # 打印总结
        self._print_summary(results)
        
        return results
    
    def _print_summary(self, results: Dict[str, bool]):
        """打印测试总结"""
        print("\n" + "="*60)
        print("测试总结")
        print("="*60)
        
        total = len(results)
        passed = sum(1 for v in results.values() if v)
        failed = total - passed
        
        for test_name, result in results.items():
            status = "✓ 通过" if result else "✗ 失败"
            print(f"{test_name:30s} {status}")
        
        print("-"*60)
        print(f"总计: {total}, 通过: {passed}, 失败: {failed}")
        print("="*60)
        
        if failed == 0:
            print("\n🎉 所有测试通过！")
        else:
            print(f"\n⚠️  有 {failed} 个测试失败")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="手动 API 测试脚本")
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="服务器主机地址 (默认: 127.0.0.1)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="服务器端口 (默认: 8000)"
    )
    parser.add_argument(
        "--wait",
        action="store_true",
        help="等待任务完成（可能需要较长时间）"
    )
    parser.add_argument(
        "--task-id",
        help="指定任务 ID（用于测试特定任务）"
    )
    parser.add_argument(
        "--task-name",
        default="manual_test",
        help="任务名称 (默认: manual_test)"
    )
    parser.add_argument(
        "--file-list",
        nargs="+",
        default=["test/bucket/sample.md"],
        help="文件列表（MinIO 路径）"
    )
    parser.add_argument(
        "--parameter-list",
        nargs="+",
        default=["Layer"],
        help="参数名称列表（当 --parameter 不是 'all' 时使用）"
    )
    parser.add_argument(
        "--parameter",
        choices=["all", "list"],
        default="list",
        help="参数选择模式：'all' 使用所有注册的参数，'list' 使用 --parameter-list 指定的参数（默认: list）"
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="循环模式：自动从 1.md 到 14.md，task-name 从 '1' 到 '14'"
    )
    
    args = parser.parse_args()
    
    base_url = f"http://{args.host}:{args.port}"
    tester = APITester(base_url)
    
    # 循环模式：处理 1.md 到 14.md
    if args.loop:
        print("="*60)
        print("循环模式：处理 1.md 到 14.md")
        print("="*60)
        
        all_results = {}
        for i in range(1, 15):  # 1 到 14
            print(f"\n\n{'#'*60}")
            print(f"处理第 {i} 个任务")
            print(f"{'#'*60}\n")
            
            # 构建文件路径和任务名称
            file_path = f"test/{i}.md"
            task_name = str(i)
            task_id = f"loop_test_{i}_{int(time.time())}"
            
            # 处理参数选择
            use_all = (args.parameter == "all")
            parameter_list = None if use_all else [{"name": name} for name in args.parameter_list]
            
            # 创建任务
            task_id_result = tester.test_create_extraction_task(
                task_id=task_id,
                task_name=task_name,
                file_list=[file_path],
                parameter_list=parameter_list,
                use_all=use_all
            )
            
            if task_id_result:
                # 获取任务状态
                tester.test_get_task_status(task_id)
                
                # 获取任务结果（可能还在处理中）
                tester.test_get_task_result(task_id)
                
                # 如果需要，等待任务完成
                if args.wait:
                    task_completed = tester.wait_for_task_completion(task_id)
                    if task_completed:
                        tester.test_get_task_result(task_id)
                
                all_results[f"task_{i}"] = True
            else:
                all_results[f"task_{i}"] = False
                print(f"⚠️  任务 {i} 创建失败，继续下一个...")
        
        # 打印循环测试总结
        print("\n" + "="*60)
        print("循环测试总结")
        print("="*60)
        total = len(all_results)
        passed = sum(1 for v in all_results.values() if v)
        failed = total - passed
        
        for task_name, result in all_results.items():
            status = "✓ 通过" if result else "✗ 失败"
            print(f"{task_name:30s} {status}")
        
        print("-"*60)
        print(f"总计: {total}, 通过: {passed}, 失败: {failed}")
        print("="*60)
        
        if failed == 0:
            print("\n🎉 所有循环测试通过！")
            sys.exit(0)
        else:
            print(f"\n⚠️  有 {failed} 个循环测试失败")
            sys.exit(1)
    
    # 处理参数选择
    use_all = (args.parameter == "all")
    parameter_list = None if use_all else [{"name": name} for name in args.parameter_list]
    
    # 如果指定了任务 ID，只测试该任务
    if args.task_id:
        print(f"测试指定任务: {args.task_id}")
        if use_all:
            print("使用所有注册的参数")
        task_id_result = tester.test_create_extraction_task(
            task_id=args.task_id,
            task_name=args.task_name,
            file_list=args.file_list,
            parameter_list=parameter_list,
            use_all=use_all
        )
        tester.test_get_task_status(args.task_id)
        tester.test_get_task_result(args.task_id)
        if args.wait:
            tester.wait_for_task_completion(args.task_id)
    else:
        # 运行所有测试
        results = tester.run_all_tests(
            wait_for_completion=args.wait,
            file_list=args.file_list,
            parameter_list=parameter_list,
            task_name=args.task_name,
            use_all=use_all,
        )
        
        # 根据结果设置退出码
        if all(results.values()):
            sys.exit(0)
        else:
            sys.exit(1)


if __name__ == "__main__":
    main()

