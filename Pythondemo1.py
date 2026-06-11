import requests
import re
import sys


def filter_data(data):
    return [item for item in data if item != ""]

def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass  


    url = 'https://fund.eastmoney.com/data/rankhandler.aspx?op=ph&dt=kf&ft=all&rs=&gs=0&sc=1nzf&st=desc&sd=2023-11-27&ed=2024-11-27&qdii=&tabSubtype=,,,,,&pi=1&pn=50&dx=1&v=0.6714046315345714'

    headers = {
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0',
        'cookie': 'qgqp_b_id=21ae41f99fecb474bee6e30b4530066c; st_si=25763365055282; st_asi=delete; ASP.NET_SessionId=xl3dc42fk2zkk44sxgkvit2s; websitepoptg_api_time=1732672471290; _adsame_fullscreen_14694=1; fund_registerAd_1=1; st_pvi=43079868354789; st_sp=2024-11-25%2010%3A19%3A12; st_inirUrl=https%3A%2F%2Fcn.bing.com%2F; st_sn=7; st_psi=2024112709544783-112200312936-9175803359',
        'referer': 'https://fund.eastmoney.com/data/fundranking.html'
    }

    try:
        response = requests.get(url=url, headers=headers)
        response.encoding = 'utf-8'  # 确保响应内容解码正确
    except Exception as e:
        print(f"请求失败: {e}")
        return

    # --- 2. 正则解析 ---
    pattern = re.compile(r'var rankData = \{datas:\[(.*?)\].*')
    match = pattern.search(response.text)

    if not match:
        print("未找到数据，请检查 Cookie 是否过期或网络是否正常。")
        return

    raw_data_str = match.group(1)
    # 分割每一行基金数据
    raw_list = raw_data_str.split('","')

    fund_list = []

    # --- 3. 数据清洗与格式化 ---
    for item in raw_list:
        parts = item.split(',')
        parts = filter_data(parts)

        # 确保数据长度足够，防止索引越界
        if len(parts) >= 9:
            try:
                # 构建字典，并将增长率转换为数字以便后续排序
                fund_info = {
                    'code': parts[0],       # 基金代码
                    'name': parts[1],       # 基金名称
                    'date': parts[3],       # 净值日期
                    'unit_nav': parts[4],   # 单位净值
                    # 去掉百分号并转为浮点数，用于比较大小
                    'daily_growth_val': float(parts[6].replace('%', '')),
                    'monthly_growth_val': float(parts[8].replace('%', '')),
                    # 保留原始字符串用于展示
                    'daily_growth': parts[6],
                    'monthly_growth': parts[8]
                }
                fund_list.append(fund_info)
            except (ValueError, IndexError):
                continue  # 跳过格式错误的数据

    if not fund_list:
        print("解析到的有效数据为空。")
        return

    # --- 4. 统计分析 (摘要信息) ---
    # 找出日增长最高的
    best_daily = max(fund_list, key=lambda x: x['daily_growth_val'])
    # 找出月增长最高的
    best_monthly = max(fund_list, key=lambda x: x['monthly_growth_val'])

    # --- 5. 生成 Markdown 内容 ---
    md_content = []

    # 标题与摘要
    md_content.append("# 📈 基金行情数据日报\n")
    md_content.append(f"**📅 数据日期**: {fund_list[0]['date']}\n")
    md_content.append(f"**📊 抓取数量**: {len(fund_list)} 只\n")
    md_content.append("\n### 🔥 重点摘要\n")
    md_content.append(f"- **今日最强**: [{best_daily['name']}({best_daily['code']})] (日涨幅: {best_daily['daily_growth']})")
    md_content.append(f"- **月度冠军**: [{best_monthly['name']}({best_monthly['code']})] (近1月涨幅: {best_monthly['monthly_growth']})\n")

    # Markdown 表格
    md_content.append("### 📋 详细数据列表\n")
    # 表头
    md_content.append("| 基金代码 | 基金名称 | 单位净值 | 日增长率 | 近1月涨幅 |")
    md_content.append("| :--- | :--- | :--- | :--- | :--- |")

    # 表格内容
    for f in fund_list:
        row = f"| {f['code']} | {f['name']} | {f['unit_nav']} | {f['daily_growth']} | {f['monthly_growth']} |"
        md_content.append(row)

    # --- 6. 输出结果 ---
    final_output = "\n".join(md_content)

    # 打印到控制台
    print(final_output)

    # (可选) 同时保存到文件，方便复制
    with open("fund_report.md", "w", encoding="utf-8") as file:
        file.write(final_output)
    print("\n✅ 报告已保存至 fund_report.md")

if __name__ == "__main__":
    main()