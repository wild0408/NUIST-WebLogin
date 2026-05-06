#!/bin/bash

# =======================================================
# 南京信息工程大学 (NUIST) 校园网自动登录脚本 (Shell版)
# 依赖环境: curl, openssl, hexdump, sha256sum, ip或者hostname
# =======================================================

# -------- 用户配置区 --------
USERNAME="手机号"
PASSWORD="密码"
IFAUTOLOGIN="1"#是否自动登录，1为自动登录，0为不自动登录，默认为1
CHANNEL="2"# 出口通道对应的数字例如0：校园网、1：电信、2：移动、3：联通
PAGESIGN="secondauth"
# ---------------------------

# 检查依赖
for cmd in curl openssl hexdump sha256sum; do
    if ! command -v $cmd &> /dev/null; then
        echo "[-] 缺少依赖命令: $cmd"
        exit 1
    fi
done

# 1. 自动获取连接目标IP时的真实IP
TARGET_IP="10.255.255.16"
# 尝试使用 ip route 获取真实来源IP
USRIPADD=$(ip route get $TARGET_IP 2>/dev/null | grep -oP 'src \K\S+')
if [ -z "$USRIPADD" ]; then
    # 备用方案
    USRIPADD=$(hostname -I 2>/dev/null | awk '{print $1}')
fi

if [ -z "$USRIPADD" ]; then
    echo "[-] 无法获取本机IP地址，请检查网络连接。"
    exit 1
fi
echo "[*] 解析到本机真实IP: $USRIPADD"

# 2. 辅助加密函数
# 将字符串转成十六进制 (Openssl 的 -K 参数需要十六进制密钥)
to_hex() {
    printf "%s" "$1" | hexdump -v -e '/1 "%02x"'
}

# AES-128-ECB 加密并输出 Hex 格式 (openssl enc 默认使用 PKCS7 Padding)
aes_encrypt() {
    local plaintext="$1"
    local hex_key="$2"
    printf "%s" "$plaintext" | openssl enc -aes-128-ecb -K "$hex_key" -nosalt 2>/dev/null | hexdump -v -e '/1 "%02x"'
}

# 3. 密钥生成
BASE_KEY="axaQiQpsdFAacccs"
BASE_KEY_HEX=$(to_hex "$BASE_KEY")

# 动态密钥: SHA256(BASE_KEY + USERNAME) 取前16个字符
DYN_KEY_STR=$(printf "%s%s" "$BASE_KEY" "$USERNAME" | sha256sum | head -c 16)
DYN_KEY_HEX=$(to_hex "$DYN_KEY_STR")

# 4. 执行各个字段的加密
ENC_USERNAME=$(aes_encrypt "$USERNAME" "$BASE_KEY_HEX")
ENC_PASSWORD=$(aes_encrypt "$PASSWORD" "$DYN_KEY_HEX")
ENC_IFAUTOLOGIN=$(aes_encrypt "$IFAUTOLOGIN" "$DYN_KEY_HEX")
ENC_CHANNEL=$(aes_encrypt "$CHANNEL" "$DYN_KEY_HEX")
ENC_PAGESIGN=$(aes_encrypt "$PAGESIGN" "$DYN_KEY_HEX")
ENC_IP=$(aes_encrypt "$USRIPADD" "$DYN_KEY_HEX")

# 5. 发送认证请求
URL="http://$TARGET_IP/api/v1/login"
echo "[*] 正在发送登录请求到 $URL ..."

PAYLOAD=$(cat <<EOF
{
    "username": "$ENC_USERNAME",
    "password": "$ENC_PASSWORD",
    "ifautologin": "$ENC_IFAUTOLOGIN",
    "channel": "$ENC_CHANNEL",
    "pagesign": "$ENC_PAGESIGN",
    "usripadd": "$ENC_IP"
}
EOF
)

RESPONSE=$(curl -s -X POST "$URL" \
    -H "Content-Type: application/json;charset=UTF-8" \
    -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/148.0.0.0 Safari/537.36" \
    -H "Origin: http://$TARGET_IP" \
    -H "Referer: http://$TARGET_IP/" \
    -d "$PAYLOAD")

# 6. 处理返回结果
if echo "$RESPONSE" | grep -q '"code":200'; then
    echo "[+] 登录成功！"
    echo "$RESPONSE"
else
    echo "[-] 登录失败或未成功："
    echo "$RESPONSE"
fi
