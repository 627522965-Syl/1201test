# 企业客服多智能体

本项目演示如何用 LangChain 和 LangGraph 处理电商客服问题。工作流先识别意图，必要时把一个问题拆成多个任务，再路由到商品、库存、订单、物流或知识处理模块，最后汇总结果。演示使用内置的商品、订单、会员和政策样例数据。

## 快速开始

建议使用 Python 3.12。克隆仓库后，在项目根目录执行命令。

```bash
git clone https://github.com/627522965-Syl/1201test.git
cd 1201test
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py "查询订单 O1001 的物流，再看看机械键盘库存，并告诉我 VIP 会员有哪些权益"
.\.venv\Scripts\python.exe -m unittest -v
```

### macOS 或 Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py "查询订单 O1001 的物流，再看看机械键盘库存，并告诉我 VIP 会员有哪些权益"
python -m unittest -v
```

## 示例与检查点

复合问题会拆成三项查询。本地样例数据中，订单 `O1001` 由顺丰快递运输，机械键盘库存为 `35`，VIP 权益包括优先客服、优先发货和专属会员服务。

单元测试使用本地规则和样例数据，无需配置 API Key。测试覆盖商品查询、库存、订单权限、物流、会员权益、退货政策和复合问题拆分。其中，普通用户 `U001` 查询他人的订单 `O1003` 时会收到权限提示。

## 可选模型配置

如需体验模型分类和回复，在运行环境中设置 `OPENAI_API_KEY`。可通过 `ROUTER_MODEL` 和 `ANSWER_MODEL` 选择模型，通过 `OPENAI_BASE_URL` 指定接口地址。真实密钥请保存在本机的环境变量中。

## 代码入口

- `main.py` 提供命令行入口。
- `enterprise_agent/workflow.py` 负责意图分类、任务路由、结果汇总和本地规则处理。
- `enterprise_agent/agents.py` 定义专业 Agent。
- `enterprise_agent/data.py` 提供演示数据。
- `tests.py` 包含本地单元测试。
