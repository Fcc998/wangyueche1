import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 生成模拟数据
def generate_sample_data():
    np.random.seed(42)
    n_records = 10000
    
    # 区域列表
    areas = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    # 生成订单ID
    order_ids = [f'ORD{i:06d}' for i in range(1, n_records + 1)]
    
    # 生成起点和终点区域
    start_areas = np.random.choice(areas, n_records)
    end_areas = np.random.choice(areas, n_records)
    
    # 生成出行时长（包含一些异常值）
    duration = np.concatenate([
        np.random.normal(30, 15, int(n_records * 0.95)),  # 正常数据
        np.random.uniform(0, 2, int(n_records * 0.025)),   # 过短异常
        np.random.uniform(120, 300, int(n_records * 0.025))  # 过长异常
    ])
    duration = np.clip(duration, 0, None)  # 确保非负
    
    # 生成车费（基于时长）
    fare = 8 + (duration * 1.5) + np.random.normal(0, 5, n_records)
    fare = np.clip(fare, 0, None)
    
    # 生成出行时间（一周内的随机时间，高峰时段增加权重）
    base_date = datetime(2024, 1, 1)
    timestamps = []
    for _ in range(n_records):
        # 随机选择一天
        day_offset = np.random.randint(0, 7)
        # 随机选择小时，高峰时段（7-9, 17-19）权重更高
        hour_weights = np.ones(24)
        hour_weights[7:10] = 3  # 早高峰
        hour_weights[17:20] = 3  # 晚高峰
        hour_weights[0:6] = 0.5  # 凌晨
        hour_weights[22:24] = 0.5  # 深夜
        hour_weights = hour_weights / hour_weights.sum()
        
        hour = np.random.choice(range(24), p=hour_weights)
        minute = np.random.randint(0, 60)
        
        timestamp = base_date + timedelta(days=int(day_offset), hours=int(hour), minutes=int(minute))
        timestamps.append(timestamp)
    
    # 创建DataFrame
    df = pd.DataFrame({
        '订单ID': order_ids,
        '起点区域': start_areas,
        '终点区域': end_areas,
        '出行时长（分钟）': duration.round(1),
        '车费': fare.round(2),
        '出行时间': timestamps
    })
    
    return df

# 数据处理：过滤异常记录
def filter_anomalies(df):
    # 过滤出行时长≤2分钟或≥120分钟的异常记录
    filtered_df = df[(df['出行时长（分钟）'] > 2) & (df['出行时长（分钟）'] < 120)].copy()
    print(f"原始数据量: {len(df)}")
    print(f"过滤后数据量: {len(filtered_df)}")
    print(f"异常数据量: {len(df) - len(filtered_df)}")
    return filtered_df

# 按小时聚合统计
def aggregate_by_hour(df):
    # 提取小时
    df['小时'] = df['出行时间'].dt.hour
    
    # 按小时聚合
    hourly_stats = df.groupby('小时').agg({
        '订单ID': 'count',
        '车费': 'mean'
    }).rename(columns={'订单ID': '订单总量', '车费': '平均车费'})
    
    hourly_stats['平均车费'] = hourly_stats['平均车费'].round(2)
    
    print("\n===== 每小时订单统计 =====")
    print(hourly_stats)
    return hourly_stats

# 计算高峰时段订单占比
def calculate_peak_ratio(df):
    df['小时'] = df['出行时间'].dt.hour
    
    total_orders = len(df)
    
    # 早高峰（7:00-9:00）
    morning_peak = df[(df['小时'] >= 7) & (df['小时'] < 10)]
    morning_ratio = len(morning_peak) / total_orders * 100
    
    # 晚高峰（17:00-19:00）
    evening_peak = df[(df['小时'] >= 17) & (df['小时'] < 20)]
    evening_ratio = len(evening_peak) / total_orders * 100
    
    print("\n===== 高峰时段订单占比 =====")
    print(f"总订单量: {total_orders}")
    print(f"早高峰订单量: {len(morning_peak)}, 占比: {morning_ratio:.2f}%")
    print(f"晚高峰订单量: {len(evening_peak)}, 占比: {evening_ratio:.2f}%")
    print(f"早晚高峰合计占比: {(morning_ratio + evening_ratio):.2f}%")
    
    return {
        '早高峰占比': morning_ratio,
        '晚高峰占比': evening_ratio
    }

# 找出热门出行区域对
def find_top_routes(df, top_n=3):
    # 创建区域对
    df['区域对'] = df['起点区域'] + '→' + df['终点区域']
    
    # 统计区域对订单量
    route_stats = df.groupby('区域对').agg({
        '订单ID': 'count'
    }).rename(columns={'订单ID': '订单量'})
    
    # 排序并取前N
    top_routes = route_stats.sort_values('订单量', ascending=False).head(top_n)
    
    print(f"\n===== 订单量最高的{top_n}个热门出行区域对 =====")
    print(top_routes)
    return top_routes

# 可视化优势说明
def visualization_advantages():
    print("\n===== 可视化优势说明 =====")
    
    print("\n1. 柱状图展示「各小时订单量」的优势：")
    print("   - 直观展示不同时段订单量差异")
    print("   - 便于识别高峰时段和低谷时段")
    print("   - 可快速比较各小时之间的订单数量")
    print("   - 横轴为时间（小时），纵轴为订单量，易于理解")
    print("   - 支持叠加多个指标（如同时展示订单量和平均车费）")
    
    print("\n2. 热力图展示「区域间出行热度」的优势：")
    print("   - 以矩阵形式展示起点区域到终点区域的订单量")
    print("   - 颜色深浅直观表示热度高低")
    print("   - 便于发现热门出行路径和区域关联")
    print("   - 可以同时展示所有区域间的流量关系")
    print("   - 支持快速识别核心区域和主要出行方向")

def main():
    print("=" * 60)
    print("网约车出行数据分析")
    print("=" * 60)
    
    # 1. 生成/加载数据
    print("\n----- 数据生成 -----")
    df = generate_sample_data()
    print(f"生成数据行数: {len(df)}")
    
    # 2. 数据过滤
    print("\n----- 异常数据过滤 -----")
    filtered_df = filter_anomalies(df)
    
    # 3. 按小时聚合
    hourly_stats = aggregate_by_hour(filtered_df)
    
    # 4. 计算高峰占比
    peak_ratios = calculate_peak_ratio(filtered_df)
    
    # 5. 找出热门区域对
    top_routes = find_top_routes(filtered_df, top_n=3)
    
    # 6. 可视化说明
    visualization_advantages()
    
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
