import unittest

from enterprise_agent.workflow import run_query


class EnterpriseAgentTests(unittest.TestCase):
    def test_product_query(self):
        self.assertEqual(run_query("机械键盘多少钱")["results"][0]["data"]["name"], "机械键盘")

    def test_inventory_query(self):
        self.assertEqual(run_query("查询机械键盘库存")["results"][0]["data"]["stock"], 35)

    def test_out_of_stock(self):
        self.assertEqual(run_query("智能手表库存")["results"][0]["data"]["stock"], 0)

    def test_order_permission(self):
        result = run_query("查询 O1003 订单", user_id="U001")
        self.assertEqual(result["results"][0]["data"]["error"], "无权查看该订单")

    def test_admin_order_permission(self):
        result = run_query("查询 O1003 订单", user_id="U003", role="admin")
        self.assertEqual(result["results"][0]["data"]["order_id"], "O1003")

    def test_logistics(self):
        result = run_query("查询 O1001 物流")
        self.assertEqual(result["results"][0]["data"]["company"], "顺丰快递")

    def test_missing_logistics(self):
        result = run_query("查询 O1002 物流")
        self.assertIn("error", result["results"][0]["data"])

    def test_membership(self):
        result = run_query("VIP 有哪些权益")
        self.assertIn("优先客服", result["results"][0]["data"]["benefits"])

    def test_policy(self):
        result = run_query("退货政策")
        self.assertIn("7天", result["results"][0]["data"]["content"])

    def test_composite_query(self):
        result = run_query("查询订单 O1001 的物流，再看看机械键盘库存，并告诉我 VIP 会员有哪些权益")
        self.assertEqual(len(result["tasks"]), 3)
        self.assertEqual(
            [item["intent"] for item in result["tasks"]],
            ["logistics", "inventory", "membership"],
        )


if __name__ == "__main__":
    unittest.main()
