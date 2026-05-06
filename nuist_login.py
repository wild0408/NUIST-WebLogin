import urllib.request
import urllib.error
import json
import sys
import socket
import hashlib

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives import padding
    from cryptography.hazmat.backends import default_backend
except ImportError:
    print("需要安装 cryptography 库，请运行: pip install cryptography")
    sys.exit(1)

# 请修改为自己的明文账号密码、运营商和IP地址
username_plain = "手机号"
password_plain = "密码"
ifautologin_plain = "1"  # "0" 表示不自动登录，"1" 表示自动登录
channel_plain = "2" # 出口通道对应的数字，例如0：校园网、1：电信、2：移动、3：联通
pagesign_plain = "secondauth"



def aes_encrypt(text: str, key_str: str) -> str:
    """使用 AES-128-ECB PKCS7Padding 进行加密，返回 Hex 格式"""
    key = key_str.encode('utf-8')
    cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(str(text).encode('utf-8')) + padder.finalize()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    return encrypted.hex()

def get_local_ip(target_ip='10.255.255.16'):
    """获取本机连接目标IP时使用的真实网卡IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 尝试连接认证服务器端口获取路由IP，无需真实发送数据
        s.connect((target_ip, 80))
        ip = s.getsockname()[0]
    except Exception:
        # 断网或其他异常时，降级使用本机名获取
        ip = socket.gethostbyname(socket.gethostname())
    finally:
        s.close()
    return ip

def login():
    url = 'http://10.255.255.16/api/v1/login'

    
    usripadd_plain = get_local_ip() # 自动获取真实IP

    print(f"[*] 解析到本机真实IP: {usripadd_plain}")

    # 前端使用了 AES-128-ECB。
    # 用户名使用固定密钥 "axaQiQpsdFAacccs" 加密
    # 其他字段全部使用基于 用户名 动态生成的 SHA256 密钥加密！
    base_key = "axaQiQpsdFAacccs"
    dynamic_key_str = hashlib.sha256((base_key + username_plain).encode('utf-8')).hexdigest()[:16]

    payload = {
        "username": aes_encrypt(username_plain, base_key),
        "password": aes_encrypt(password_plain, dynamic_key_str),
        "ifautologin": aes_encrypt(ifautologin_plain, dynamic_key_str),
        "channel": aes_encrypt(channel_plain, dynamic_key_str),
        "pagesign": aes_encrypt(pagesign_plain, dynamic_key_str), 
        "usripadd": aes_encrypt(usripadd_plain, dynamic_key_str)
    }

    headers = {
        'Content-Type': 'application/json;charset=UTF-8',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36 Edg/148.0.0.0',
        'Accept': 'application/json, text/plain, */*',
        'Origin': 'http://10.255.255.16',
        'Referer': 'http://10.255.255.16/'
    }

    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers=headers, method='POST')
    
    print(f"[*] 正在尝试登录校园网 ({url})...")
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            resp_data = response.read().decode('utf-8')
            resp_json = json.loads(resp_data)
            
            if resp_json.get('code') == 200:
                print("\n[+] 登录成功！")
                data_info = resp_json.get('data', {})
                print(f"    账号: {data_info.get('username')}")
                print(f"    出口: {data_info.get('outport')}")
                print(f"    当前IP: {data_info.get('usripadd')}")
            else:
                print("\n[-] 登录失败！")
                print("    服务器返回:", resp_json)
                
    except urllib.error.URLError as e:
        print("\n[-] 网络请求失败，请确保你的WiFi/网线已经连接，并且当前处于未认证状态。")
        print("    错误详情:", e)
    except json.JSONDecodeError:
        print("\n[-] 解析服务器响应失败，可能被重定向到了其他页面。")

if __name__ == '__main__':
    login()
