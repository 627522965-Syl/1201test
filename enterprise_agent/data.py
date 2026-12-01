PRODUCTS = {
    "P001": {"name": "无线蓝牙耳机", "price": 299, "stock": 120},
    "P002": {"name": "机械键盘", "price": 399, "stock": 35},
    "P003": {"name": "智能手表", "price": 899, "stock": 0},
    "P004": {"name": "便携显示器", "price": 1299, "stock": 15},
    "P005": {"name": "无线鼠标", "price": 129, "stock": 80},
}

ORDERS = {
    "O1001": {"user_id": "U001", "product_id": "P001", "amount": 299, "status": "shipped"},
    "O1002": {"user_id": "U001", "product_id": "P002", "amount": 399, "status": "paid"},
    "O1003": {"user_id": "U002", "product_id": "P003", "amount": 899, "status": "completed"},
    "O1004": {"user_id": "U002", "product_id": "P004", "amount": 1299, "status": "cancelled"},
}

LOGISTICS = {
    "O1001": {"company": "顺丰快递", "status": "运输中"},
    "O1003": {"company": "京东物流", "status": "已签收"},
}

MEMBERS = {
    "VIP": ["优先客服", "优先发货", "专属会员服务"],
    "normal": ["普通客服", "标准配送服务"],
}

POLICIES = {
    "return": "符合退货条件的商品，自签收之日起7天内可以申请无理由退货。",
    "shipping": "普通订单预计付款后48小时内发货，VIP订单享有优先发货服务。",
    "membership": "VIP会员享有优先客服、优先发货及专属会员服务。",
}
