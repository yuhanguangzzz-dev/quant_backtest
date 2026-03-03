# ==========================================================
# Main.py: 系统统一调用中心 (后端 API 接口库)
# ==========================================================
import pandas as pd
import datetime as dt
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Today, TradeDay
from data.loaddata import StockData
from data.Update import update_All_data
from strategy import strategy_low_vol_breakout
from backtest import run_backtest_engine, analyze_and_plot_excess_return


# ==========================================
# 接口 1：数据维护系统 (供前端“更新数据”按钮调用)
# ==========================================
def api_update_market_data():
    """
    触发全市场数据的增量/全量更新
    """
    print("=" * 50)
    print(">>> [系统提示] 正在连接 Tushare 数据中心...")
    print(">>> [系统提示] 正在校验本地数据并拉取最新日线行情...")

    # 这里的 TradeDay 是 config.py 里预加载的交易日历
    update_All_data(TradeDayList=TradeDay, enddate=Today)

    print(">>> [系统提示] 所有数据更新与复权计算已完成！")
    print("=" * 50)
    return True


# ==========================================
# 接口 2：回测执行系统 (供前端“开始回测”按钮调用)
# ==========================================
def api_run_backtest(strategy_name="low_vol", benchmark_id="000300.SH", max_pos_weight=0.04):
    """
    执行策略回测并返回评价报告
    """
    print("=" * 50)
    print(">>> [系统提示] 正在加载本地高速缓存数据...")
    data = StockData()
    data.load_all()

    # 提取量价矩阵
    high_df = data.Daily.high
    low_df = data.Daily.low
    close_df = data.Daily.close
    pre_close_df = data.Daily.pre_close
    open_df = data.Daily.open
    pct_chg_df = data.Daily.pct_chg
    amount_df = data.Daily.amount

    print(f">>> [系统提示] 正在运算策略信号: {strategy_name} ...")
    # 【未来扩展点】：这里可以写一个 if-else 或字典映射，根据前端传来的 strategy_name 调用不同的策略函数
    signal_matrix = strategy_low_vol_breakout(high_df, low_df, close_df, pre_close_df)

    print(">>> [系统提示] 正在启动状态机回测引擎...")
    abs_returns, engine_stats = run_backtest_engine(
        signal_matrix, open_df, close_df, pre_close_df, pct_chg_df, amount_df, fixed_weight=max_pos_weight
    )

    print(f">>> [系统提示] 正在生成相对于 {benchmark_id} 的超额评价报告...")
    excess_returns, report_metrics = analyze_and_plot_excess_return(
        portfolio_returns=abs_returns,
        engine_stats=engine_stats,
        index_id=benchmark_id
    )

    print("\n" + "★" * 15 + " 回测体检报告 " + "★" * 15)
    for k, v in report_metrics.items():
        print(f"{k.rjust(12)} : {v}")
    print("★" * 42)

    # 将字典返回，方便未来前端框架提取并渲染成网页表格
    return report_metrics


if __name__ == '__main__':
    # 你可以自由地组合调用它们

    # 1. 如果觉得数据不够新，把下面这行取消注释跑一下
    # api_update_market_data()

    # 2. 直接基于本地数据跑回测
    api_run_backtest(strategy_name="low_vol", benchmark_id="000300.SH")