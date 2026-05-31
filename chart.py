import matplotlib.pyplot as plt
from typing import Mapping


def show_monthly_charts(total: float, by_category: Mapping[str, float], year: int, month: int) -> None:
    categories = list(by_category.keys())
    amounts = list(by_category.values())
    if not categories:
        categories = ["其他"]
        amounts = [0.0]

    plt.figure(figsize=(10, 4))

    plt.subplot(1, 2, 1)
    plt.pie(amounts, labels=categories, autopct="%.1f%%", startangle=90, textprops={"fontsize": 9})
    plt.title(f"{year}年{month}月消費分類比例")

    plt.subplot(1, 2, 2)
    plt.bar(categories, amounts, color="#4C72B0")
    plt.title(f"{year}年{month}月各類別消費")
    plt.ylabel("金額")
    plt.xticks(rotation=45, ha="right")

    plt.suptitle(f"本月消費總額：{total:.2f}")
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()
