from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import json
from datetime import datetime
from PIL import Image
import io
import base64
import re

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'receipts'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

DB_PATH = 'database.db'

def init_db():
    """初始化資料庫"""
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_name TEXT,
                date TEXT,
                amount REAL,
                category TEXT,
                raw_text TEXT,
                image_data TEXT,
                created_at TEXT
            )
        ''')
        conn.commit()
        conn.close()

def classify_store(store_name: str) -> str:
    """根據店家名稱進行自動分類"""
    name = store_name.lower()
    mapping = {
        "飲食": ["餐", "食", "麥當勞", "星巴克", "便利商店", "7-11", "全家", "美食", "咖啡", "牛肉麵", "便當", "麵包"],
        "交通": ["捷運", "火車", "客運", "計程車", "taxi", "uber", "bus", "交通"],
        "娛樂": ["電影", "電影院", "遊樂", "娛樂", "咖啡廳", "遊戲", "ktv", "書店"],
        "購物": ["購物", "百貨", "商城", "購物中心", "服飾", "鞋", "化妝", "網購", "蝦皮", "momo"],
    }
    for category, keywords in mapping.items():
        for keyword in keywords:
            if keyword in name:
                return category
    return "其他"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/save-receipt', methods=['POST'])
def save_receipt():
    """保存收據資料"""
    try:
        data = request.json
        store_name = data.get('store_name', '')
        date = data.get('date', '')
        amount = float(data.get('amount', 0))
        raw_text = data.get('raw_text', '')
        image_data = data.get('image_data', '')
        
        category = classify_store(store_name)
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO receipts (store_name, date, amount, category, raw_text, image_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (store_name, date, amount, category, raw_text, image_data, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'category': category})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/get-receipts', methods=['GET'])
def get_receipts():
    """取得所有收據紀錄"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM receipts ORDER BY id DESC')
        rows = cursor.fetchall()
        conn.close()
        
        receipts = [dict(row) for row in rows]
        return jsonify(receipts)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/get-monthly-summary', methods=['GET'])
def get_monthly_summary():
    """取得本月消費統計"""
    try:
        now = datetime.now()
        year = now.year
        month = now.month
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT SUM(amount) AS total FROM receipts WHERE date LIKE ?',
            (f'{year:04d}-{month:02d}%',)
        )
        total_row = cursor.fetchone()
        total = total_row[0] or 0.0
        
        cursor.execute(
            'SELECT category, SUM(amount) AS sum FROM receipts WHERE date LIKE ? GROUP BY category',
            (f'{year:04d}-{month:02d}%',)
        )
        by_category = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        
        return jsonify({'total': total, 'by_category': by_category})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
