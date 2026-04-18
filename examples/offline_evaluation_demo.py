"""
离线评估示例脚本

此脚本演示如何使用 Evidently 进行完整的离线评估流程，包括：
1. 准备数据集
2. 创建报告并添加指标和测试
3. 运行评估
4. 获取清晰的测试结果摘要
5. 查看失败测试的详细信息
6. 导出结果

运行方式：
    python examples/offline_evaluation_demo.py
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np

src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from evidently import Report, Dataset, DataDefinition
from evidently.metrics import (
    RowCount,
    ColumnCount,
    MeanValue,
    MaxValue,
    MinValue,
    MissingValueCount,
    UniqueValueCount,
    DuplicatedRowCount,
    ValueDrift,
)
from evidently.tests import gt, lt, gte, lte, eq, not_eq, is_in, not_in
from evidently.presets import DataSummaryPreset, DataDriftPreset
from evidently.legacy.tests.base_test import TestStatus


def create_sample_datasets():
    """创建示例数据集"""
    print("=" * 60)
    print("步骤 1: 创建示例数据集")
    print("=" * 60)

    np.random.seed(42)

    reference_data = pd.DataFrame({
        "id": range(1, 1001),
        "age": np.random.normal(35, 10, 1000).astype(int),
        "income": np.random.normal(50000, 15000, 1000),
        "category": np.random.choice(["A", "B", "C", "D"], 1000),
        "score": np.random.uniform(0, 100, 1000),
        "target": np.random.choice([0, 1], 1000),
    })

    current_data = pd.DataFrame({
        "id": range(1, 801),
        "age": np.random.normal(45, 15, 800).astype(int),
        "income": np.random.normal(55000, 20000, 800),
        "category": np.random.choice(["A", "B", "C", "D", "E"], 800),
        "score": np.random.uniform(10, 90, 800),
        "target": np.random.choice([0, 1], 800),
    })

    current_data.loc[0:5, "income"] = None
    current_data.loc[10:15, "age"] = None

    ref_dataset = Dataset.from_pandas(
        reference_data,
        data_definition=DataDefinition(
            numerical_columns=["age", "income", "score"],
            categorical_columns=["category", "target"],
            id_column="id",
        )
    )

    cur_dataset = Dataset.from_pandas(
        current_data,
        data_definition=DataDefinition(
            numerical_columns=["age", "income", "score"],
            categorical_columns=["category", "target"],
            id_column="id",
        )
    )

    print(f"参考数据集: {reference_data.shape[0]} 行, {reference_data.shape[1]} 列")
    print(f"当前数据集: {current_data.shape[0]} 行, {current_data.shape[1]} 列")
    print(f"当前数据集中的缺失值:")
    print(f"  income: {current_data['income'].isnull().sum()} 个")
    print(f"  age: {current_data['age'].isnull().sum()} 个")
    print()

    return ref_dataset, cur_dataset


def demo_basic_metrics_with_tests(reference, current):
    """演示：使用基本指标和测试"""
    print("=" * 60)
    print("步骤 2: 使用基本指标和测试进行离线评估")
    print("=" * 60)

    report = Report(
        [
            RowCount(tests=[gt(500)]),
            ColumnCount(tests=[eq(6)]),
            MeanValue(column="age", tests=[lt(100)]),
            MeanValue(column="income", tests=[gt(40000)]),
            MissingValueCount(column="income", tests=[lte(10)]),
            MissingValueCount(column="age", tests=[eq(0)]),
            MinValue(column="score", tests=[gte(0)]),
            MaxValue(column="score", tests=[lte(100)]),
        ],
        include_tests=True,
    )

    print("运行报告...")
    snapshot = report.run(current, reference)
    print()

    print("-" * 60)
    print("方式 1: 使用 print_test_summary() 打印摘要")
    print("-" * 60)
    all_passed = snapshot.print_test_summary(verbose=True)
    print()

    print("-" * 60)
    print("方式 2: 使用 test_summary() 获取结构化摘要")
    print("-" * 60)
    summary = snapshot.test_summary()

    print(f"总测试数: {summary['total']}")
    print(f"通过: {summary['passed']}")
    print(f"失败: {summary['failed']}")
    print(f"警告: {summary['warning']}")
    print(f"错误: {summary['error']}")
    print(f"是否全部通过: {summary['all_passed']}")
    print()

    if summary["failed_tests"]:
        print("失败测试详情:")
        for test in summary["failed_tests"]:
            print(f"  - 名称: {test['name']}")
            print(f"    描述: {test['description']}")
            print(f"    指标: {test['metric_id']}")
            print()

    print("-" * 60)
    print("方式 3: 使用 get_*_tests() 获取特定状态的测试")
    print("-" * 60)

    passed_tests = snapshot.get_passed_tests()
    failed_tests = snapshot.get_failed_tests()
    warning_tests = snapshot.get_warning_tests()

    print(f"通过的测试: {len(passed_tests)} 个")
    for test in passed_tests[:3]:
        print(f"  ✓ {test.name}: {test.description}")

    if failed_tests:
        print(f"\n失败的测试: {len(failed_tests)} 个")
        for test in failed_tests:
            print(f"  ✗ {test.name}: {test.description}")
            print(f"    状态: {test.status.value}")
            print(f"    指标ID: {test.metric_config.metric_id}")

    if warning_tests:
        print(f"\n警告的测试: {len(warning_tests)} 个")
        for test in warning_tests:
            print(f"  ⚠ {test.name}: {test.description}")

    print()
    return snapshot


def demo_preset_with_drift_detection(reference, current):
    """演示：使用 Preset 进行数据漂移检测"""
    print("=" * 60)
    print("步骤 3: 使用 Preset 进行数据漂移检测")
    print("=" * 60)

    report = Report(
        [
            DataSummaryPreset(),
            DataDriftPreset(),
        ],
        include_tests=True,
    )

    print("运行报告 (含数据摘要和漂移检测)...")
    snapshot = report.run(current, reference)
    print()

    summary = snapshot.test_summary()
    print(f"漂移检测测试摘要:")
    print(f"  总测试数: {summary['total']}")
    print(f"  通过: {summary['passed']}")
    print(f"  失败: {summary['failed']}")

    if summary["failed_tests"]:
        print(f"\n检测到的漂移列:")
        for test in summary["failed_tests"]:
            print(f"  - {test['name']}: {test['description']}")

    print()
    return snapshot


def demo_export_results(snapshot, output_dir):
    """演示：导出评估结果"""
    print("=" * 60)
    print("步骤 4: 导出评估结果")
    print("=" * 60)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    html_path = output_path / "evaluation_report.html"
    json_path = output_path / "evaluation_results.json"

    snapshot.save_html(str(html_path))
    print(f"✓ HTML 报告已保存到: {html_path}")

    snapshot.save_json(str(json_path))
    print(f"✓ JSON 结果已保存到: {json_path}")

    summary_json = snapshot.test_summary()
    summary_path = output_path / "test_summary.json"
    import json
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary_json, f, ensure_ascii=False, indent=2, default=str)
    print(f"✓ 测试摘要已保存到: {summary_path}")

    print()

    print("-" * 60)
    print("使用 dict() 获取指标和测试的完整数据")
    print("-" * 60)
    full_data = snapshot.dict()

    print(f"指标数量: {len(full_data['metrics'])}")
    print(f"测试数量: {len(full_data['tests'])}")

    if full_data["metrics"]:
        print(f"\n前 3 个指标:")
        for metric in full_data["metrics"][:3]:
            print(f"  - {metric.get('metric_name', 'Unknown')}: {metric.get('value', 'N/A')}")

    print()


def demo_ci_workflow(reference, current):
    """演示：模拟 CI/CD 工作流中的离线评估"""
    print("=" * 60)
    print("步骤 5: 模拟 CI/CD 工作流")
    print("=" * 60)

    report = Report(
        [
            RowCount(tests=[gte(500)]),
            MissingValueCount(column="age", tests=[lte(5)]),
            MissingValueCount(column="income", tests=[lte(5)]),
            MeanValue(column="score", tests=[gt(0)]),
            ValueDrift(column="age", tests=[lte(0.3)]),
        ],
        include_tests=True,
    )

    print("运行 CI 质量检查...")
    snapshot = report.run(current, reference)
    print()

    print("CI 质量检查结果:")
    print("-" * 40)

    all_passed = snapshot.print_test_summary(verbose=False)
    print()

    if all_passed:
        print("✅ CI 检查通过！可以部署。")
        exit_code = 0
    else:
        print("❌ CI 检查失败！请修复问题后重试。")

        failed = snapshot.get_failed_tests()
        errors = snapshot.get_error_tests()

        print(f"\n需要修复的问题:")
        for test in failed + errors:
            status_icon = "✗" if test.status == TestStatus.FAIL else "⚠"
            print(f"  {status_icon} [{test.status.value}] {test.name}")
            print(f"      {test.description}")

        exit_code = 1

    print(f"\n退出码: {exit_code}")
    print()

    return exit_code


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("    Evidently 离线评估完整示例")
    print("=" * 60 + "\n")

    reference, current = create_sample_datasets()

    snapshot1 = demo_basic_metrics_with_tests(reference, current)

    snapshot2 = demo_preset_with_drift_detection(reference, current)

    output_dir = Path(__file__).parent.parent / "output"
    demo_export_results(snapshot1, output_dir)

    exit_code = demo_ci_workflow(reference, current)

    print("=" * 60)
    print("示例完成！")
    print("=" * 60)
    print()
    print("主要新增功能:")
    print("  - snapshot.test_summary(): 获取结构化的测试摘要")
    print("  - snapshot.print_test_summary(): 打印人类可读的测试摘要")
    print("  - snapshot.get_passed_tests(): 获取所有通过的测试")
    print("  - snapshot.get_failed_tests(): 获取所有失败的测试")
    print("  - snapshot.get_warning_tests(): 获取所有警告的测试")
    print("  - snapshot.get_error_tests(): 获取所有错误的测试")
    print()
    print("输出文件:")
    print(f"  - HTML 报告: {output_dir / 'evaluation_report.html'}")
    print(f"  - JSON 结果: {output_dir / 'evaluation_results.json'}")
    print(f"  - 测试摘要: {output_dir / 'test_summary.json'}")
    print()

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
