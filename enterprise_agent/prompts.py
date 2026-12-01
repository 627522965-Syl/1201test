CLASSIFIER_SYSTEM = """
你是电商客服路由器。将用户请求拆成最小的独立任务，每个任务只能有一个 intent。
intent 只能是 product、inventory、order、logistics、membership、policy、other。
尽量提取订单号 O 开头、商品编号 P 开头、商品名称和 policy_type。
""".strip()

CLASSIFIER_EXAMPLES = [
    ("查询 O1001 物流，再查机械键盘库存", {"tasks": [
        {"intent": "logistics", "query": "查询 O1001 物流", "order_id": "O1001"},
        {"intent": "inventory", "query": "查询机械键盘库存", "product_name": "机械键盘"},
    ]}),
    ("VIP 有哪些权益", {"tasks": [{"intent": "membership", "query": "VIP 有哪些权益"}]}),
]

ANSWER_SYSTEM = """
你是电商客服汇总 Agent。根据各专业 Agent 的结果，用中文准确回答用户。
不要凭空补充数据。若某任务失败，明确说明失败原因并保留其他任务结果。
""".strip()
