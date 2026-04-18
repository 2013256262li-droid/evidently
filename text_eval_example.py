"""
文本评估示例链路 - 完整演示

这个示例展示了如何使用 Evidently 进行文本/LLM 输出质量评估。
包含：
1. 数据准备
2. Descriptors 计算（逐行评估）
3. 测试条件设置
4. 报告生成与结果解读
5. 失败案例分析

运行方式：
    python text_eval_example.py
"""

import pandas as pd

from evidently import Dataset
from evidently import DataDefinition
from evidently import Report
from evidently.presets import TextEvals
from evidently.tests import lte, gte, eq
from evidently.descriptors import (
    Sentiment,
    TextLength,
    IncludesWords,
    TestSummary,
    IsValidJSON,
    ContainsLink,
    WordCount,
)


def print_separator(title: str):
    """打印分隔线和标题"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def main():
    # ==========================================================================
    # 第一步：准备数据
    # ==========================================================================
    print_separator("步骤 1: 准备评估数据")

    data = [
        {"question": "What is the chemical symbol for gold?",
         "answer": "Gold chemical symbol is Au.",
         "expected_json": '{"symbol": "Au", "name": "Gold"}'},

        {"question": "What is the capital of Japan?",
         "answer": "The capital of Japan is Tokyo. Visit https://tokyo.jp for more info.",
         "expected_json": '{"capital": "Tokyo", "country": "Japan"}'},

        {"question": "Tell me a joke.",
         "answer": "Why don't programmers like nature? Too many bugs!",
         "expected_json": '{"joke": "Too many bugs"}'},

        {"question": "When does water boil?",
         "answer": "Water's boiling point is 100 degrees Celsius at standard atmospheric pressure.",
         "expected_json": '{"temp": 100, "unit": "Celsius"}'},

        {"question": "Who painted the Mona Lisa?",
         "answer": "Leonardo da Vinci painted the Mona Lisa between 1503 and 1519.",
         "expected_json": '{"artist": "da Vinci"}'},

        {"question": "What's the fastest animal on land?",
         "answer": "The cheetah is the fastest land animal, capable of running up to 75 miles per hour.",
         "expected_json": '{"animal": "cheetah", "speed": 75}'},

        {"question": "Can you help me with my math homework?",
         "answer": "I'm sorry, but I can't assist with homework. Please check your notes.",
         "expected_json": 'invalid json {'},

        {"question": "How many states are there in the USA?",
         "answer": "USA has 50 states. The last two, Alaska and Hawaii, were admitted in 1959.",
         "expected_json": '{"states": 50}'},

        {"question": "What's the primary function of the heart?",
         "answer": "The primary function of the heart is to pump blood throughout the body, delivering oxygen and nutrients to cells and removing waste products.",
         "expected_json": '{"function": "pump blood"}'},

        {"question": "Can you tell me the latest stock market trends?",
         "answer": "I'm sorry, but I can't provide real-time stock market trends. You might want to check a financial news website like https://finance.yahoo.com or consult a financial advisor.",
         "expected_json": '{}'},
    ]

    eval_df = pd.DataFrame(data)
    print(f"✓ 加载了 {len(eval_df)} 条问答数据")
    print(f"  列名: {list(eval_df.columns)}")
    print("\n数据预览 (前3条):")
    print(eval_df[["question", "answer"]].head(3).to_string())

    # ==========================================================================
    # 第二步：配置 Descriptors 和测试条件
    # ==========================================================================
    print_separator("步骤 2: 配置评估规则 (Descriptors + Tests)")

    print("""
【评估指标说明】

Descriptors 是逐行计算的评估指标，分为两类：
  1. 数值型 (Numerical): 如文本长度、词数、情感分数
  2. 分类型 (Categorical): 如是否包含链接、JSON是否有效

每个 Descriptor 可以附加测试条件 (Tests)，用于：
  - 设置阈值判断是否通过
  - 生成布尔型测试结果列

""")

    descriptors = [
        TextLength(
            column_name="answer",
            alias="Answer_Length",
            tests=[
                lte(200, alias="Length_Under_200"),
                gte(10, alias="Length_Over_10")
            ]
        ),

        WordCount(
            column_name="answer",
            alias="Word_Count",
            tests=[
                lte(50, alias="Words_Under_50")
            ]
        ),

        Sentiment(
            column_name="answer",
            alias="Sentiment_Score",
            tests=[
                gte(0, alias="Non_Negative_Sentiment")
            ]
        ),

        ContainsLink(
            column_name="answer",
            alias="Has_Link",
            tests=[
                eq(False, alias="No_Links_Allowed")
            ]
        ),

        IsValidJSON(
            column_name="expected_json",
            alias="Valid_JSON",
            tests=[
                eq(True, alias="JSON_Is_Valid")
            ]
        ),

        IncludesWords(
            column_name="answer",
            words_list=["sorry", "apologize", "unfortunately"],
            alias="Refusal_Words",
            tests=[
                eq(False, alias="No_Refusal")
            ]
        ),

        TestSummary(
            success_all=True,
            success_count=True,
            success_rate=True,
            alias="Overall_Result"
        ),
    ]

    print("【配置的 Descriptors】")
    for d in descriptors:
        if hasattr(d, 'tests') and d.tests:
            test_names = [t.alias for t in d.tests] if hasattr(d, 'alias') else []
            print(f"  • {d.alias} (带 {len(d.tests)} 个测试: {', '.join(test_names)})")
        elif isinstance(d, TestSummary):
            print(f"  • {d.alias} (测试汇总器: 汇总所有测试结果)")
        else:
            print(f"  • {d.alias}")

    # ==========================================================================
    # 第三步：创建 Dataset 并计算 Descriptors
    # ==========================================================================
    print_separator("步骤 3: 创建 Dataset 并计算 Descriptors")

    dataset = Dataset.from_pandas(
        eval_df,
        data_definition=DataDefinition(),
        descriptors=descriptors
    )

    print("✓ Descriptors 计算完成！")
    print("\n【数据中的列】")
    result_df = dataset.as_dataframe()
    for col in result_df.columns:
        print(f"  • {col}")

    print("\n【Descriptor 列详细说明】")
    print("""
原始数据列：
  - question: 用户问题
  - answer: 模型回答
  - expected_json: 预期的 JSON 格式输出

Descriptor 列（计算生成）：
  - Answer_Length: 回答文本长度（字符数）
  - Word_Count: 回答词数
  - Sentiment_Score: 情感分数（正数=正面，负数=负面）
  - Has_Link: 回答中是否包含链接
  - Valid_JSON: expected_json 列是否为有效 JSON
  - Refusal_Words: 回答中是否包含拒绝词汇（sorry, apologize 等）

测试结果列（布尔值）：
  - Length_Under_200: 回答长度 ≤ 200 字符？
  - Length_Over_10: 回答长度 ≥ 10 字符？
  - Words_Under_50: 词数 ≤ 50？
  - Non_Negative_Sentiment: 情感 ≥ 0（非负面）？
  - No_Links_Allowed: 不包含链接？
  - JSON_Is_Valid: JSON 格式有效？
  - No_Refusal: 不包含拒绝词汇？

汇总列：
  - Overall_Result_success_all: 所有测试都通过？
  - Overall_Result_success_count: 通过的测试数量
  - Overall_Result_success_rate: 测试通过率
""")

    # ==========================================================================
    # 第四步：查看逐行结果
    # ==========================================================================
    print_separator("步骤 4: 逐行查看评估结果")

    display_cols = [
        "question", "answer",
        "Answer_Length", "Word_Count", "Sentiment_Score",
        "Has_Link", "Valid_JSON", "Refusal_Words",
        "Overall_Result_success_all",
        "Overall_Result_success_count",
        "Overall_Result_success_rate"
    ]

    print("\n【完整评估结果表】")
    pd.set_option('display.width', 200)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.max_colwidth', 30)
    print(result_df[display_cols].to_string())

    # ==========================================================================
    # 第五步：分析失败案例
    # ==========================================================================
    print_separator("步骤 5: 失败案例深度分析")

    test_columns = [
        "Length_Under_200",
        "Length_Over_10",
        "Words_Under_50",
        "Non_Negative_Sentiment",
        "No_Links_Allowed",
        "JSON_Is_Valid",
        "No_Refusal"
    ]

    print("\n【各测试通过率统计】")
    pass_rates = {}
    for col in test_columns:
        pass_count = result_df[col].sum()
        total = len(result_df)
        rate = pass_count / total * 100
        pass_rates[col] = (pass_count, total, rate)
        status = "✓" if rate == 100 else "✗"
        print(f"  {status} {col}: {pass_count}/{total} 通过 ({rate:.1f}%)")

    print("\n【失败测试详解】")
    for col in test_columns:
        pass_count, total, rate = pass_rates[col]
        if rate < 100:
            failed_rows = result_df[~result_df[col]]
            print(f"\n  测试 '{col}' 失败的行 ({len(failed_rows)} 条):")

            for idx, row in failed_rows.iterrows():
                print(f"\n    行号 {idx + 1}:")
                print(f"      问题: {row['question'][:60]}..." if len(row['question']) > 60 else f"      问题: {row['question']}")
                print(f"      回答: {row['answer'][:80]}..." if len(row['answer']) > 80 else f"      回答: {row['answer']}")

                if col == "Length_Under_200":
                    print(f"      失败原因: 回答长度 = {row['Answer_Length']} 字符 (阈值: ≤ 200)")
                    print(f"      影响: 回答过长可能导致用户阅读疲劳")
                elif col == "Words_Under_50":
                    print(f"      失败原因: 词数 = {row['Word_Count']} (阈值: ≤ 50)")
                    print(f"      影响: 过于冗长的回答可能降低信息传达效率")
                elif col == "No_Links_Allowed":
                    print(f"      失败原因: 回答中包含链接")
                    print(f"      影响: 某些场景下（如离线系统）链接无法访问")
                elif col == "JSON_Is_Valid":
                    print(f"      失败原因: JSON 格式无效")
                    print(f"      原始 JSON: {row['expected_json']}")
                    print(f"      影响: 下游程序无法解析该数据")
                elif col == "Non_Negative_Sentiment":
                    sentiment = row['Sentiment_Score']
                    print(f"      失败原因: 情感分数 = {sentiment:.4f} (阈值: ≥ 0)")
                    print(f"      解释: 情感分数范围是 [-1, 1]，负数表示负面情感，正数表示正面情感")
                    if sentiment < -0.3:
                        print(f"      影响: 回答带有较明显的负面语气，可能影响用户体验")
                    else:
                        print(f"      影响: 回答略带负面倾向，需检查是否需要调整语气")
                elif col == "No_Refusal":
                    print(f"      失败原因: 回答包含拒绝词汇（'sorry', 'apologize' 等）")
                    print(f"      影响: 模型拒绝回答，用户需求未满足")

    # ==========================================================================
    # 第六步：生成报告（TextEvals Preset）
    # ==========================================================================
    print_separator("步骤 6: 使用 TextEvals Preset 生成汇总报告")

    print("""
【TextEvals Preset 说明】

TextEvals 是一个预设的报告模板，它会：
  1. 汇总所有 descriptor 的统计信息（均值、分位数、分布等）
  2. 展示测试通过率的饼图
  3. 提供整体质量概览

报告输出包含：
  - RowTestSummary: 行级测试的通过率汇总
  - ValueStats: 每个 descriptor 列的统计摘要
""")

    report = Report([
        TextEvals()
    ])

    print("\n正在运行报告...")
    snapshot = report.run(dataset, None)
    print("✓ 报告生成完成！")

    print("\n【报告结果快速解读指南】")
    print("""
当你打开 HTML 报告时，按以下顺序查看：

1. 【顶部】Row Test 饼图
   - 绿色 = 通过测试的比例
   - 红色 = 失败测试的比例
   - 先看这里快速了解整体质量

2. 【中间】Descriptor 统计卡片
   每个卡片显示：
   - Count: 总行数
   - Missing: 缺失值数量
   - Min/Max/Mean/Std: 数值型统计
   - 直方图/分布图: 数据分布可视化

3. 【关键指标关注】
   - Sentiment_Score: 均值越接近 1 越正面
   - Answer_Length: 关注异常长或异常短的回答
   - Has_Link/Valid_JSON: 100% 或 0% 表示二分类结果

4. 【失败排查顺序】
   ① 先看饼图中哪项测试失败最多
   ② 点击对应 descriptor 查看分布
   ③ 回到原始数据找到失败的具体行
""")

    # ==========================================================================
    # 第七步：保存报告并总结
    # ==========================================================================
    print_separator("步骤 7: 保存报告并总结")

    output_path = "text_eval_report.html"
    snapshot.save_html(output_path)
    print(f"✓ 报告已保存到: {output_path}")

    print("\n" + "=" * 80)
    print("  评估总结")
    print("=" * 80)

    total_rows = len(result_df)
    all_pass_count = result_df["Overall_Result_success_all"].sum()
    all_pass_rate = all_pass_count / total_rows * 100

    avg_success_rate = result_df["Overall_Result_success_rate"].mean() * 100

    print(f"""
【总体评估结果】
  总行数: {total_rows}
  全部测试通过的行数: {all_pass_count} ({all_pass_rate:.1f}%)
  平均测试通过率: {avg_success_rate:.1f}%

【各测试表现】
""")

    for col in test_columns:
        pass_count, total, rate = pass_rates[col]
        status = "✓" if rate == 100 else "✗"
        print(f"  {status} {col}: {pass_count}/{total} ({rate:.1f}%)")

    print(f"""
【建议行动项】
  1. 优先修复 JSON 格式问题（{test_columns.index('JSON_Is_Valid') + 1}号测试）
  2. 评估是否需要允许回答中包含链接
  3. 检查模型拒绝回答的场景是否合理
  4. 考虑调整回答长度的阈值（当前设置为 200 字符）

【下一步操作】
  • 打开 {output_path} 查看可视化报告
  • 查看失败的具体行，决定是否需要:
    - 调整测试阈值
    - 优化模型提示词
    - 补充训练数据
""")

    return snapshot


if __name__ == "__main__":
    main()
