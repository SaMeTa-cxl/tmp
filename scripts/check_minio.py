#!/usr/bin/env python3
"""
MinIO 连接和 Bucket 检查脚本

用于调试 MinIO 连接问题，检查 bucket 是否存在。
如果指定的 bucket 不存在，会自动尝试创建。

使用方法:
    python scripts/check_minio.py
    
或者指定配置和 bucket:
    python scripts/check_minio.py --endpoint 192.168.140.5:19000 --access-key minioadmin --secret-key minioadmin --bucket my_bucket
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from pcb_pipeline.utils.minio_client import MinIOClient
from pcb_pipeline.utils.config import get_config


def check_minio_connection(
    endpoint: str = None,
    access_key: str = None,
    secret_key: str = None,
    secure: bool = None,
    bucket_name: str = None,
):
    """检查 MinIO 连接和 bucket 信息"""
    
    print("=" * 60)
    print("MinIO 连接检查")
    print("=" * 60)
    
    # 获取配置
    if endpoint is None or access_key is None or secret_key is None:
        config = get_config()
        endpoint = endpoint or config.minio_endpoint
        access_key = access_key or config.minio_access_key
        secret_key = secret_key or config.minio_secret_key
        secure = secure if secure is not None else (config.minio_secure if hasattr(config, 'minio_secure') else False)
    
    print(f"\n配置信息:")
    print(f"  Endpoint: {endpoint}")
    print(f"  Access Key: {access_key[:4]}***" if access_key else "  Access Key: None")
    print(f"  Secret Key: {'*' * len(secret_key) if secret_key else 'None'}")
    print(f"  Secure (HTTPS): {secure}")
    
    try:
        # 创建客户端
        print(f"\n正在连接 MinIO 服务器...")
        client = MinIOClient(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )
        print("✓ MinIO 客户端创建成功")
        
        # 列出所有 bucket
        print(f"\n正在列出所有 bucket...")
        buckets = client.list_buckets()
        print(f"✓ 找到 {len(buckets)} 个 bucket:")
        for i, bucket in enumerate(buckets, 1):
            print(f"  {i}. {bucket}")
        
        # 如果指定了 bucket，检查是否存在
        if bucket_name:
            print(f"\n正在检查 bucket '{bucket_name}'...")
            exists = client.bucket_exists(bucket_name)
            if exists:
                print(f"✓ Bucket '{bucket_name}' 存在")
            else:
                print(f"✗ Bucket '{bucket_name}' 不存在")
                print(f"\n可用的 bucket 列表:")
                for i, bucket in enumerate(buckets, 1):
                    print(f"  {i}. {bucket}")
                
                # 尝试创建 bucket
                print(f"\n正在创建 bucket '{bucket_name}'...")
                if client.create_bucket(bucket_name):
                    print(f"✓ Bucket '{bucket_name}' 创建成功")
                else:
                    print(f"✗ Bucket '{bucket_name}' 创建失败")
                    return False
        
        print("\n" + "=" * 60)
        print("检查完成！")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        print(f"\n错误类型: {type(e).__name__}")
        import traceback
        print(f"\n详细错误信息:")
        traceback.print_exc()
        print("\n" + "=" * 60)
        print("检查失败！")
        print("=" * 60)
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="MinIO 连接和 Bucket 检查脚本")
    parser.add_argument(
        "--endpoint",
        help="MinIO 服务器端点 (例如: 192.168.140.5:19000)"
    )
    parser.add_argument(
        "--access-key",
        help="MinIO 访问密钥"
    )
    parser.add_argument(
        "--secret-key",
        help="MinIO 秘密密钥"
    )
    parser.add_argument(
        "--secure",
        action="store_true",
        help="使用 HTTPS 连接"
    )
    parser.add_argument(
        "--bucket",
        help="要检查的 bucket 名称（如果不存在会自动创建）"
    )
    
    args = parser.parse_args()
    
    success = check_minio_connection(
        endpoint=args.endpoint,
        access_key=args.access_key,
        secret_key=args.secret_key,
        secure=args.secure,
        bucket_name=args.bucket,
    )
    
    # 如果连接成功，上传测试文件到 test bucket
    if success:
        print("\n" + "=" * 60)
        print("上传测试文件到 test bucket")
        print("=" * 60)
        
        # 创建 MinIO 客户端
        try:
            client = MinIOClient(
                endpoint=args.endpoint,
                access_key=args.access_key,
                secret_key=args.secret_key,
                secure=args.secure,
            )
            
            # 确保 test bucket 存在
            bucket_name = "test"
            if not client.bucket_exists(bucket_name):
                print(f"\n正在创建 bucket '{bucket_name}'...")
                if client.create_bucket(bucket_name):
                    print(f"✓ Bucket '{bucket_name}' 创建成功")
                else:
                    print(f"✗ Bucket '{bucket_name}' 创建失败")
                    sys.exit(1)
            else:
                print(f"\n✓ Bucket '{bucket_name}' 已存在")
            
            # 上传文件 1.md 到 14.md
            scripts_dir = Path(__file__).parent
            uploaded_count = 0
            failed_count = 0
            
            for i in range(1, 15):  # 1 到 14
                file_name = f"{i}.md"
                file_path = scripts_dir / file_name
                object_name = file_name
                
                if file_path.exists():
                    print(f"\n正在上传 {file_name}...")
                    if client.upload_file(bucket_name, object_name, str(file_path)):
                        print(f"✓ {file_name} 上传成功")
                        uploaded_count += 1
                    else:
                        print(f"✗ {file_name} 上传失败")
                        failed_count += 1
                else:
                    print(f"\n⚠ {file_name} 文件不存在，跳过")
                    failed_count += 1
            
            print("\n" + "=" * 60)
            print("上传完成")
            print("=" * 60)
            print(f"成功: {uploaded_count} 个文件")
            print(f"失败: {failed_count} 个文件")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n✗ 上传文件时出错: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

