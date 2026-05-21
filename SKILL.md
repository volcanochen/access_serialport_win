---
name: access_serialport_win
description: Windows 串口设备访问技能，使用 Python + pyserial 实现 expect 风格的串口交互。当用户需要通过串口（COM 端口）连接和访问远程设备（如 嵌入式Linux操作系统,开源欧拉，开源鸿蒙操作系统）时自动触发。当遇到串口返回信息异常，需要专门处理串口交互时自动触发。
---

# Windows 串口访问技能

## 核心模块

`scripts/serial_expect.py` - SerialExpect 类，提供 expect 风格的串口通信

### 主要方法

| 方法 | 说明 |
|------|------|
| `connect()` | 打开串口连接 |
| `disconnect()` | 关闭串口连接 |
| `ensure_logged_in()` | 自动检测登录状态并登录 |
| `exec_command(cmd)` | 执行命令并返回输出 |

### 使用示例

```python
from serial_expect import SerialExpect

# 方式 1：显式连接/断开
se = SerialExpect('COM5', 115200)
se.connect()
se.ensure_logged_in()
output = se.exec_command('ip addr show')
se.disconnect()

# 方式 2：上下文管理器
with SerialExpect('COM5', 115200) as se:
    se.ensure_logged_in()
    output = se.exec_command('hostname')
```

## 脚本说明

| 脚本 | 功能 |
|------|------|
| `scripts/serial_expect.py` | 核心 SerialExpect 类模块 |
| `scripts/serial_pyserial.py` | 获取网络配置示例 |
| `scripts/test_serial.py` | 完整测试套件 |

## 使用方法

### 查看网络配置

```bash
python scripts/serial_pyserial.py
```

### 运行测试

```bash
python scripts/test_serial.py
```

### 自定义命令

创建新脚本引用 serial_expect：

```python
from serial_expect import SerialExpect

with SerialExpect('COM5', 115200) as se:
    se.ensure_logged_in()
    # 执行你的命令
    print(se.exec_command('your command'))
```

## 登录凭据

默认凭据（示例，生产环境请修改）：
- 用户名：`admin`
- 密码：`We2DE34iweWwEDnf5qurb777giuiu`

**安全提示**：默认密码仅用于测试环境，生产环境应使用自定义凭据。

在 `ensure_logged_in()` 调用时传入自定义凭据：

```python
se.ensure_logged_in(username='root', password='your_password')
```

## 串口参数

- 默认端口：COM5
- 默认波特率：115200
- 默认超时：2.0 秒

### RK3568 特别配置

**注意**：RK3568 开发板使用 1500000 (1.5M) 波特率，非标准 115200！

```python
# RK3568 配置
se = SerialExpect('COM5', baudrate=1500000, timeout=2.0)
```

| 参数 | 值 |
|------|-----|
| 波特率 | 1500000 (1.5M) |
| 数据位 | 8 |
| 停止位 | 1 |
| 奇偶校验 | None |
| 流控制 | None (必须关闭) |

## 依赖

- Python 3.x
- pyserial (`pip install pyserial`)
