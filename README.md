# 南京信息工程大学 (NUIST) 校园网自动登录脚本

这是一个专为南京信息工程大学（NUIST）新版校园网认证系统编写的自动登录脚本，支持破解最新的前端 AES 加密机制。提供了 **Python** 和 **Shell (Bash)** 两个独立版本，满足 Windows/Linux 服务器、软路由（如 OpenWrt）、树莓派等不同环境的自动化需求。

## 🌟 特性

- **支持新版前端加密通信**：深度还原了新版前端使用 AES-128-ECB + 动态 SHA256 密钥 对账号、密码、IP、运营商等字段的加密逻辑。
- **自动获取本机真实 IP**：无论你是多网卡还是复杂的路由环境，脚本都能通过巧妙的方式自动探测连接到认证服务器 (10.255.255.16) 时使用的真实局域网 IP。
- **多语言双版本双擎**：
  - 
uist_login.py: 依赖 cryptography 的标准 Python 实现，适合 Windows 或装有 Python 环境的设备。
  - 
uist_login.sh: 纯 Linux 工具链实现，仅依赖内置的 curl, openssl, hexdump, sha256sum，适合 OpenWrt、NAS、及各种无 Python 环境的轻量级 Linux 终端。

## 🚀 快速使用

### 步骤 1: 修改账号配置
不论你使用哪个版本的脚本，请使用文本编辑器打开脚本（
uist_login.py 或 
uist_login.sh），在文件头部的配置区填入你的信息：

`python
# 示例配置区
USERNAME="手机号"    # 你的手机号
PASSWORD="你的密码"         # 校园网密码
IFAUTOLOGIN="1"           # 1代表下次自动登录
CHANNEL="2"               # 出口通道对应数字 (0: 校园网, 1: 电信, 2: 移动, 3: 联通)
`

### 步骤 2: 运行脚本

**👉 对于 Python 版本 (
uist_login.py)**：
1. 安装必备的密码学库：
   ``bash
   pip install cryptography
   ``
2. 直接执行脚本：
   ``bash
   python nuist_login.py
   ``

**👉 对于 Shell 版本 (
uist_login.sh)**：
1. 赋予执行权限：
   ``bash
   chmod +x nuist_login.sh
   ``
2. 运行脚本：
   ``bash
   ./nuist_login.sh
   ``

*（提示：你可以将 .sh 脚本的路径加入 Linux 的 crontab 定时任务，或者 
c.local 中实现断网自动重连和开机自启）*

## 🔍 技术原理解析

新版校园网前端网关 (10.255.255.16) 采用了动态派生密钥的防抓包机制：
1. **基础密钥**：前端硬编码了一个 Base Key 为 xaQiQpsdFAacccs。
2. **用户名加密**：username 字段直接使用该 Base Key 通过 AES-128-ECB (PKCS7Padding) 加密。
3. **动态密钥生成**：前端将 Base Key 与 用户名 字符串拼接，并计算 SHA256 哈希值，截取其前 16 位字符作为 Dynamic Key。
4. **其他字段加密**：password、channel、usripadd 等剩下的所有认证字段，均使用上述算出的 Dynamic Key 进行 AES-128-ECB 加密后提交。

脚本内部已完美复刻上述逻辑。

## 📜 免责声明
本脚本仅供学习与测试网络协议使用，请妥善保管自己的密码，不要将包含你个人明文密码的脚本随意发送给他人。