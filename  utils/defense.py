def generate_defense(attack_type, ips):
    """根据攻击类型和IP生成防御策略"""
    if not ips:
        return "请选择至少一个攻击IP"
    
    ip_list = ", ".join(ips)
    defense = f"### 防御策略（针对 {attack_type}，IP：{ip_list}）\n\n"
    
    # UFW策略
    defense += "#### 1. UFW 防火墙规则\n"
    for ip in ips:
        defense += f"sudo ufw deny from {ip} to any\n"
    if "DDoS" in attack_type:
        defense += "sudo ufw limit 80/tcp  # 对HTTP端口限速，缓解DDoS\n"
    if "SSH" in attack_type:
        defense += "sudo ufw limit ssh  # 限制SSH连接频率，防止暴力破解\n"
    
    # iptables策略
    defense += "\n#### 2. iptables 规则\n"
    for ip in ips:
        defense += f"iptables -A INPUT -s {ip} -j DROP  # 丢弃来自该IP的所有请求\n"
    if "SQL Injection" in attack_type:
        defense += 'iptables -A INPUT -p tcp --dport 80 -m string --string "UNION SELECT" --algo bm -j DROP  # 拦截常见SQL注入特征\n'
    
    # Fortinet策略思路
    defense += "\n#### 3. Fortinet 防火墙策略思路\n"
    defense += f"1. 创建地址对象：将 {ip_list} 加入黑名单地址组\n"
    defense += f"2. 创建应用控制规则：阻断与 {attack_type} 相关的应用签名\n"
    defense += "3. 启用DoS保护：针对SYN Flood等攻击设置阈值\n"
    defense += "4. 配置日志审计：记录该地址组的所有访问行为\n"
    
    return defense