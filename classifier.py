def classify_store(store_name: str) -> str:
    """根據店家名稱關鍵字進行自動分類。"""
    name = store_name.lower()
    mapping = {
        "飲食": ["餐", "食", "麥當勞", "星巴克", "便利商店", "7-11", "全家", "美食", "咖啡", "牛肉麵", "便當", "麵包"],
        "交通": ["捷運", "火車", "客運", "計程車", "taxi", "uber", "bus", "交通"],
        "娛樂": ["電影", "電影院", "遊樂", "娛樂", "咖啡廳", "遊戲", "KTV", "書店"],
        "購物": ["購物", "百貨", "商城", "購物中心", "服飾", "鞋", "化妝", "網購", "蝦皮", "momo", "購買"],
    }
    for category, keywords in mapping.items():
        for keyword in keywords:
            if keyword in name:
                return category
    return "其他"
