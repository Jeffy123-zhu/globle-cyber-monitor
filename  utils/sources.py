import pandas as pd
import os
import requests
from datetime import datetime

def load_sample():
    """加载本地样例数据"""
    try:
        df = pd.read_csv("data/sample_attacks.csv")
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        return df
    except Exception as e:
        print(f"加载样例数据失败：{e}")
        return pd.DataFrame(columns=["timestamp", "ip", "country", "attack_type"])

def fetch_otx(api_key=None):
    """从OTX API拉取数据（需API Key）"""
    if not api_key:
        print("未提供OTX API Key，使用样例数据")
        return load_sample()
    
    try:
        url = "https://otx.alienvault.com/api/v1/indicators/IPv4/1.1.1.1/general"
        headers = {"X-OTX-API-KEY": api_key}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            raise Exception(f"API请求失败：{response.status_code}")
        
        data = response.json()
        sample_data = [
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ip": data.get("indicator", "1.1.1.1"),
                "country": data.get("country_code", "Unknown"),
                "attack_type": "Malware Communication"
            }
        ]
        return pd.DataFrame(sample_data)
    except Exception as e:
        print(f"OTX数据拉取失败：{e}，使用样例数据")
        return load_sample()

def fetch_abuseipdb(api_key=None):
    """从AbuseIPDB拉取数据（需API Key）"""
    if not api_key:
        print("未提供AbuseIPDB API Key，使用样例数据")
        return load_sample()
    
    try:
        url = "https://api.abuseipdb.com/api/v2/check"
        params = {"ipAddress": "8.8.8.8", "maxAgeInDays": 30}
        headers = {"Key": api_key, "Accept": "application/json"}
        response = requests.get(url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            raise Exception(f"API请求失败：{response.status_code}")
        
        data = response.json()["data"]
        sample_data = [
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ip": data.get("ipAddress", "8.8.8.8"),
                "country": data.get("countryCode", "Unknown"),
                "attack_type": "Spamming" if data.get("abuseConfidenceScore", 0) > 50 else "Suspicious Activity"
            }
        ]
        return pd.DataFrame(sample_data)
    except Exception as e:
        print(f"AbuseIPDB数据拉取失败：{e}，使用样例数据")
        return load_sample()