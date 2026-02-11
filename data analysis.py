#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站知识区Top 100数据分析 - 优化版（正确删除异常值）
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# 设置图表样式和中文字体支持
sns.set_style("whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

# ============================================================================
# 第一步：加载数据
# ============================================================================
print("正在加载数据...")
df = pd.read_csv(r"C:\Users\曹思源\Desktop\b夹\bilibili_knowledge_ranking22.csv")
print(f"✓ 成功加载 {len(df)} 条视频数据")

# ============================================================================
# 第二步：数据清洗 - 删除异常数据
# ============================================================================
print("\n正在清洗数据...")
print(f"清洗前数据量: {len(df)}")

# 先查看第86行（CSV文件第86行 = DataFrame索引85，因为有表头）
print("\n检查第86行数据:")
if len(df) > 85:
    row_86 = df.iloc[84]  # CSV第86行 = 索引85
    print(f"  标题: {row_86['title']}")
    print(f"  UP主: {row_86['author']}")
    print(f"  时长: {row_86['duration_min']:.1f}分钟")
    print(f"  播放量: {row_86['view_count']:,}")
    
    # 删除这一行
    print(f"\n删除异常数据...")
    df = df.drop(df.index[84]).reset_index(drop=True)
    print(f"✓ 已删除: {row_86['title'][:50]}...")

print(f"清洗后数据量: {len(df)}")
print("✓ 数据清洗完成")

# 验证删除结果
print("\n验证删除结果 - 显示时长最长的5个视频:")
top_duration = df.nlargest(5, 'duration_min')[['title', 'author', 'duration_min', 'view_count']]
for idx, row in top_duration.iterrows():
    print(f"  {row['title'][:40]}... - {row['duration_min']:.1f}分钟, {row['view_count']:,}播放")

# ============================================================================
# 第三步：计算关键指标
# ============================================================================
print("\n正在计算互动指标...")

# 综合互动率 = (点赞+投币+收藏) / 播放量 * 100
df['engagement_rate'] = (df['like'] + df['coin'] + df['favorite']) / df['view_count'] * 100

# 点赞率 = 点赞数 / 播放量 * 100
df['like_rate'] = df['like'] / df['view_count'] * 100

# 投币率 = 投币数 / 播放量 * 100
df['coin_rate'] = df['coin'] / df['view_count'] * 100

# 收藏率 = 收藏数 / 播放量 * 100
df['favorite_rate'] = df['favorite'] / df['view_count'] * 100

print("✓ 互动指标计算完成")

# ============================================================================
# 第四步：视频时长分类
# ============================================================================
print("\n正在对视频时长进行分类...")

# 将视频按时长分为5个区间
df['duration_cat'] = pd.cut(df['duration_min'], 
                            bins=[0, 2, 5, 10, 20, 200],
                            labels=['0-2min', '2-5min', '5-10min', '10-20min', '20min+'])

print("✓ 时长分类完成")

# ============================================================================
# 第五步：基础统计分析
# ============================================================================
print("\n" + "="*80)
print("基础数据统计")
print("="*80)

print("\n[核心指标]")
print(f"总播放量: {df['view_count'].sum()/100000000:.2f}亿")
print(f"平均播放量: {df['view_count'].mean()/10000:.1f}万")
print(f"中位数播放量: {df['view_count'].median()/10000:.1f}万")
print(f"平均点赞率: {df['like_rate'].mean():.2f}%")
print(f"平均投币率: {df['coin_rate'].mean():.2f}%")
print(f"平均收藏率: {df['favorite_rate'].mean():.2f}%")
print(f"平均视频时长: {df['duration_min'].mean():.1f}分钟")
print(f"中位数视频时长: {df['duration_min'].median():.1f}分钟")

# ============================================================================
# 第六步：深度洞察分析
# ============================================================================
print("\n" + "="*80)
print("深度洞察分析")
print("="*80)

print("\n[洞察1：最佳视频时长]")
print("分析不同时长区间的表现...")

# 按时长分组，计算每组的平均互动率、播放量、点赞率
duration_stats = df.groupby('duration_cat', observed=True).agg({
    'engagement_rate': 'mean',  # 平均互动率
    'view_count': 'mean',        # 平均播放量
    'like_rate': 'mean',         # 平均点赞率
    'coin_rate': 'mean',         # 平均投币率
    'title': 'count'             # 视频数量
}).rename(columns={'title': 'count'}).round(2)

# 找出互动率最高的时长区间
best_duration = duration_stats['engagement_rate'].idxmax()
print(f"✓ 最佳时长区间: {best_duration}")
print(f"  该区间视频数量: {duration_stats.loc[best_duration, 'count']:.0f}个")
print(f"  该区间平均互动率: {duration_stats.loc[best_duration, 'engagement_rate']:.2f}%")
print(f"  该区间平均播放量: {duration_stats.loc[best_duration, 'view_count']/10000:.1f}万")
print(f"  该区间平均点赞率: {duration_stats.loc[best_duration, 'like_rate']:.2f}%")

print("\n各时长区间详细数据:")
for idx, row in duration_stats.iterrows():
    print(f"  {idx}: {row['count']:.0f}个视频, 平均播放{row['view_count']/10000:.1f}万, 互动率{row['engagement_rate']:.2f}%")



# ============================================================================
# 第七步：数据可视化
# ============================================================================
print("\n" + "="*80)
print("生成可视化图表...")
print("="*80)

# 创建一个大画布，包含6个子图（2行3列）
fig = plt.figure(figsize=(20, 11))

# 图表1：Top 20播放量视频横向柱状图
print("\n生成图表1: Top 20播放量视频...")
ax1 = plt.subplot(2, 3, 1)
top20_display = df.nlargest(20, 'view_count')[['title', 'view_count']].sort_values('view_count')
bars1 = ax1.barh(range(len(top20_display)), top20_display['view_count']/10000, color='steelblue')
ax1.set_yticks(range(len(top20_display)))
ax1.set_yticklabels([t[:30]+'...' if len(t)>30 else t for t in top20_display['title']], fontsize=8)
ax1.set_xlabel('播放量 (万)', fontsize=10)
ax1.set_title('Top 20 播放量视频', fontweight='bold', fontsize=12)
ax1.grid(axis='x', alpha=0.3)
# 添加数值标签
for i, bar in enumerate(bars1):
    width = bar.get_width()
    ax1.text(width, bar.get_y() + bar.get_height()/2, f'{width:.0f}万', 
             ha='left', va='center', fontsize=7)

# 图表2：视频时长分布直方图
print("生成图表2: 视频时长分布...")
ax2 = plt.subplot(2, 3, 2)
n, bins, patches = ax2.hist(df['duration_min'], bins=35, color='mediumseagreen', 
                             edgecolor='black', alpha=0.7)
# 添加中位数和平均值线
ax2.axvline(df['duration_min'].median(), color='red', linestyle='--', linewidth=2, 
           label=f'中位数: {df["duration_min"].median():.1f}分钟')
ax2.axvline(df['duration_min'].mean(), color='orange', linestyle='--', linewidth=2, 
           label=f'平均值: {df["duration_min"].mean():.1f}分钟')
ax2.set_xlabel('时长 (分钟)', fontsize=10)
ax2.set_ylabel('视频数量', fontsize=10)
ax2.set_title('视频时长分布', fontweight='bold', fontsize=12)
ax2.legend(fontsize=9)
ax2.grid(alpha=0.3)

# 图表3：不同时长区间的互动率对比柱状图
print("生成图表3: 不同时长的互动率对比...")
ax3 = plt.subplot(2, 3, 3)
duration_engagement = df.groupby('duration_cat', observed=True)['engagement_rate'].mean()
bars3 = ax3.bar(range(len(duration_engagement)), duration_engagement.values, 
               color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'],
               edgecolor='black', linewidth=1.5)
ax3.set_xticks(range(len(duration_engagement)))
ax3.set_xticklabels(duration_engagement.index, rotation=25, ha='right', fontsize=9)
ax3.set_ylabel('平均互动率 (%)', fontsize=10)
ax3.set_title('不同时长区间的互动率', fontweight='bold', fontsize=12)
ax3.grid(axis='y', alpha=0.3)
# 在柱子上方添加数值标签
for i, bar in enumerate(bars3):
    height = bar.get_height()
    ax3.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

# 图表4：播放量vs时长散点图（颜色表示互动率）
print("生成图表4: 播放量与时长关系散点图...")
ax4 = plt.subplot(2, 3, 4)
scatter = ax4.scatter(df['duration_min'], df['view_count']/10000, 
                     c=df['engagement_rate'], s=80, alpha=0.6, cmap='viridis',
                     edgecolors='black', linewidth=0.5)
ax4.set_xlabel('时长 (分钟)', fontsize=10)
ax4.set_ylabel('播放量 (万)', fontsize=10)
ax4.set_title('播放量 vs 时长 (颜色=互动率)', fontweight='bold', fontsize=12)
cbar = plt.colorbar(scatter, ax=ax4)
cbar.set_label('互动率 (%)', fontsize=9)
ax4.grid(alpha=0.3)

# 图表5：三大互动指标对比柱状图
print("生成图表5: 互动指标对比...")
ax5 = plt.subplot(2, 3, 5)
metrics = ['点赞率', '投币率', '收藏率']
values = [df['like_rate'].mean(), df['coin_rate'].mean(), df['favorite_rate'].mean()]
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
bars5 = ax5.bar(metrics, values, color=colors, edgecolor='black', alpha=0.8, linewidth=1.5)
ax5.set_ylabel('比率 (%)', fontsize=10)
ax5.set_title('平均互动指标对比', fontweight='bold', fontsize=12)
ax5.grid(axis='y', alpha=0.3)
# 在柱子上方添加百分比标签
for i, bar in enumerate(bars5):
    height = bar.get_height()
    ax5.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

# 图表6：点赞率分布箱线图
print("生成图表6: 互动指标分布...")
ax6 = plt.subplot(2, 3, 6)
bp = ax6.boxplot([df['like_rate'], df['coin_rate'], df['favorite_rate']], 
                  labels=['点赞率', '投币率', '收藏率'],
                  patch_artist=True,
                  boxprops=dict(facecolor='lightblue', alpha=0.7),
                  medianprops=dict(color='red', linewidth=2),
                  whiskerprops=dict(color='black', linewidth=1.5),
                  capprops=dict(color='black', linewidth=1.5))
ax6.set_ylabel('比率 (%)', fontsize=10)
ax6.set_title('互动指标分布（箱线图）', fontweight='bold', fontsize=12)
ax6.grid(axis='y', alpha=0.3)

# 调整子图间距并保存
plt.tight_layout()
plt.savefig('bilibili_analysis.png', dpi=300, bbox_inches='tight')
print("\n✓ 图表已保存: bilibili_analysis.png")

# ============================================================================
# 第八步：输出结论和建议
# ============================================================================
print("\n" + "="*80)
print("数据分析结论")
print("="*80)

print(f"""
📊 关键发现:

最佳视频时长: {best_duration}
   • 该区间有 {duration_stats.loc[best_duration, 'count']:.0f} 个视频
   • 平均互动率: {duration_stats.loc[best_duration, 'engagement_rate']:.2f}%
   • 平均播放量: {duration_stats.loc[best_duration, 'view_count']/10000:.1f}万
   • 这个时长既能保证内容深度，又不会让观众疲劳 """)

