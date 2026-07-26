"""批量测试脚本

读取 tests/test_questions.json，对每个问题跑 RAG，记录答案和耗时，
输出到 outputs/test_results_<时间戳>.json。
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path

from . import config
from .rag import ask


def main():
    config.ensure_dirs()

    test_path = config.TESTS_DIR / "test_questions.json"
    if not test_path.exists():
        print(f"[错误] 找不到 {test_path}")
        return

    data = json.loads(test_path.read_text(encoding="utf-8"))
    questions = data["test_questions"]
    print(f"[测试] 共 {len(questions)} 个问题\n")

    results: list[dict] = []
    for i, q in enumerate(questions, start=1):
        qid = q["id"]
        text = q["question"]
        print(f"[{i}/{len(questions)}] {qid}: {text}")
        t0 = time.time()
        try:
            a = ask(text, show_thinking=False)
            elapsed = time.time() - t0
            ans_text = a.answer
            hit_count = len(a.hits)
            top_source = a.hits[0].source if a.hits else "无"
        except Exception as e:
            elapsed = time.time() - t0
            ans_text = f"[ERROR] {e}"
            hit_count = 0
            top_source = "无"

        print(f"  → {elapsed:.1f}s · {hit_count} 命中 · 首源 {top_source}")
        print(f"  答案预览：{ans_text[:100]}...")

        results.append({
            "id": qid,
            "category": q["category"],
            "question": text,
            "answer": ans_text,
            "thinking": "",
            "hit_count": hit_count,
            "top_source": top_source,
            "elapsed_sec": round(elapsed, 2),
            "expected_keywords": q.get("expected_keywords", []),
        })

        # 写一份"截断版"到 outputs/，便于论文引用
        out_live = config.OUTPUTS_DIR / f"live_{qid}.txt"
        out_live.write_text(
            f"问题：{text}\n\n答案：\n{ans_text}\n\n"
            f"参考资料：{hit_count} 条，首源 {top_source}\n"
            f"耗时：{elapsed:.1f}s\n",
            encoding="utf-8",
        )

    # 汇总
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = config.OUTPUTS_DIR / f"test_results_{ts}.json"
    out_path.write_text(
        json.dumps({"timestamp": ts, "results": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"\n[完成] 结果写入 {out_path}")

    # 简表
    avg_t = sum(r["elapsed_sec"] for r in results) / len(results)
    print(f"\n===== 测试汇总 =====")
    print(f"问题数：{len(results)}")
    print(f"平均耗时：{avg_t:.1f}s")
    print(f"平均命中：{sum(r['hit_count'] for r in results) / len(results):.1f} 条")


if __name__ == "__main__":
    main()