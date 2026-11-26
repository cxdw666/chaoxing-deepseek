# -*- coding: utf-8 -*-
"""自检：验证 DeepSeek key 是否可用、答题链路是否通畅。
用法：python check_answer.py
"""
import os
import sys
import main as m

INI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "学习通刷课.ini")
if not os.path.isfile(INI):
    sys.exit("找不到 学习通刷课.ini，请先从 学习通刷课.ini.example 复制一份并填写 key")

from api.answer import Tiku

_, cfg, _ = m.load_config_from_file(INI)
key = cfg.get("key") or ""
print("[provider]", cfg.get("provider"), "| model", cfg.get("model"), "| endpoint", cfg.get("endpoint"))
print("[key]", (key[:10] + "..." + key[-4:]) if len(key) > 14 else "(未填)")
tiku = Tiku.get_tiku_from_config(cfg, config_path=INI)
tiku.init_tiku()
print("[DISABLE]", tiku.DISABLE)
print("[连接检查]", tiku.check_llm_connection())
q = {"title": "在C语言中，表达式 7/2 的值是", "options": "A 3.5\nB 3\nC 4\nD 3.0", "type": "single"}
print("[答题测试]", q["title"], "->", tiku.query(q))
