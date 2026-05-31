import cv2
import os
from datetime import datetime

RECEIPTS_DIR = os.path.join(os.path.dirname(__file__), "receipts")

os.makedirs(RECEIPTS_DIR, exist_ok=True)


def capture_receipt_image() -> str:
    """使用電腦鏡頭拍攝收據並儲存影像檔案。"""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("無法開啟攝影機，請確認相機是否可用。")

    print("請按空白鍵拍照，Esc 鍵取消。")
    image_path = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("請按空白鍵拍照", frame)
        key = cv2.waitKey(1)

        if key == 27:  # ESC
            break
        if key == 32:  # Space
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = os.path.join(RECEIPTS_DIR, f"receipt_{timestamp}.png")
            cv2.imwrite(image_path, frame)
            print(f"已儲存影像: {image_path}")
            break

    cap.release()
    cv2.destroyAllWindows()

    if not image_path:
        raise RuntimeError("拍照已取消或相機讀取失敗。")

    return image_path
