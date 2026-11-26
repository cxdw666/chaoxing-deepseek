# -*- coding: utf-8 -*-
import json, re
from openai import OpenAI
import main as m
from api.base import (is_subsequence, best_option_by_similarity, multi_cut, clean_res,
                      normalize_text, get_option_text)

import os as _os
INI = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "学习通刷课.ini")
_, cfg, _ = m.load_config_from_file(INI)
client = OpenAI(base_url=cfg["endpoint"], api_key=cfg["key"])
SYS = {
 "single": "本题为单选题，你只能选择一个选项，请根据题目和选项回答问题，以json格式输出正确的选项内容，示例回答：{\"Answer\": [\"答案\"]}。除此之外不要输出任何多余的内容，也不要使用MD语法。",
 "multiple": "本题为多选题，你必须选择两个或以上选项，请根据题目和选项回答问题，以json格式输出正确的选项内容，示例回答：{\"Answer\": [\"答案1\",\"答案2\"]}。除此之外不要输出任何多余的内容，也不要使用MD语法。",
 "judgement": "本题为判断题，你只能回答正确或者错误，请根据题目和选项回答问题，以json格式输出正确的答案，示例回答：{\"Answer\": [\"正确\"]}。除此之外不要输出任何多余的内容，也不要使用MD语法。",
 "completion": "本题为填空题，你必须根据语境和相关知识填入合适的内容，请根据题目回答问题，以json格式输出正确的答案，示例回答：{\"Answer\": [\"答案\"]}。除此之外不要输出任何多余的内容，也不要使用MD语法。",
}
QS = [
 ("single", "int a=5,b=2; printf(\"%d\",a/b); 输出", "A 2.5\nB 2\nC 3\nD 0", "B"),
 ("single", "int x=10; printf(\"%d\", x/10); 输出", "A 10\nB 12\nC 1\nD 21", "C"),
 ("single", "sizeof(int) 通常是", "A 1\nB 2\nC 4\nD 8", "C"),
 ("single", "表达式 3+4*2 的值是", "A 14\nB 11\nC 10\nD 8", "B"),
 ("single", "函数 strcpy 的功能是", "A 连接两个字符串\nB 复制字符串\nC 比较两字符串\nD 求长度", "B"),
 ("single", "int f(int n){return n<=1?1:n*f(n-1);} f(4)=", "A 4\nB 10\nC 24\nD 120", "C"),
 ("judgement", "C语言中数组名可以整体赋值给另一个数组名。", "对\n错", ("F",)),
 ("multiple", "属于合法用户标识符的是", "A _abc\nB 2abc\nC int\nD sum_1", "AD"),
 ("completion", "求字符串长度的库函数是____。", "", "strlen"),
 ("single", "while 循环中 break 的作用是", "A 结束本次循环\nB 跳出整个循环\nC 继续下次循环\nD 退出函数", "B"),
]

def ask(qt, title, options):
    user = ("题目：" + title) if not options else ("题目：" + title + "\n选项：" + options)
    r = client.chat.completions.create(model=cfg["model"],
        messages=[{"role": "system", "content": SYS[qt]}, {"role": "user", "content": user}],
        extra_body={"thinking": {"type": "disabled"}})
    c = (r.choices[0].message.content or "").strip()
    try:
        m2 = re.search(r"\{[^{}]*\}", c, re.S)
        d2 = json.loads(m2.group(0)) if m2 else json.loads(c)
        a = d2.get("Answer") or []
        return [str(x) for x in a] if isinstance(a, list) else [str(a)]
    except Exception:
        return []

def match_old(qt, options, res):
    if not res: return ""
    if not options: return res[0]
    opts = multi_cut(options) or []
    if qt == "judgement": return res[0]
    t = clean_res(res)[0]
    if qt == "multiple":
        out = ""
        for a in clean_res(res):
            hit = False
            for o in opts:
                if is_subsequence(a, o): out += o[:1]; hit = True; break
            if not hit:
                L = best_option_by_similarity(a, opts, threshold=0.8)
                if L: out += L
        return "".join(sorted(set(out)))
    for o in opts:
        if is_subsequence(t, o): return o[:1]
    return best_option_by_similarity(t, opts, threshold=0.8)

def match_new(qt, options, res):
    if not res: return ""
    if not options: return res[0]
    opts = multi_cut(options) or []
    if qt == "judgement": return res[0]
    t = clean_res(res)[0] if clean_res(res) else ""
    if qt == "multiple":
        out = ""
        for a in clean_res(res):
            hit = False
            an = normalize_text(a)
            for o in opts:
                if normalize_text(get_option_text(o)) == an: out += o[:1]; hit = True; break
            if not hit:
                L = best_option_by_similarity(a, opts, threshold=0.62)
                if L: out += L
            if not hit:
                for o in opts:
                    if is_subsequence(a, o): out += o[:1]; break
        return "".join(sorted(set(out)))
    m3 = re.match(r'^(?:选项|答案)?\s*([A-Za-z])\s*[.、:：)）]?', t.strip())
    if m3 and any(o[:1].upper() == m3.group(1).upper() for o in opts):
        return m3.group(1).upper()
    tn = normalize_text(t)
    for o in opts:
        if normalize_text(get_option_text(o)) == tn: return o[:1]
    L = best_option_by_similarity(t, opts, threshold=0.62)
    if L: return L
    for o in opts:
        if is_subsequence(t, o): return o[:1]
    return ""

def ok(gold, got, qt):
    if not got: return False
    got = got.upper()
    if qt == "judgement":
        return got in ("错", "错误", "FALSE", "F", "×") and gold[0] == "F"
    return got == gold.upper()

old_ok = new_ok = 0
for qt, title, options, gold in QS:
    res = ask(qt, title, options)
    o1, o2 = match_old(qt, options, res), match_new(qt, options, res)
    a1, a2 = ok(gold, o1, qt), ok(gold, o2, qt)
    old_ok += a1; new_ok += a2
    print((" 旧OK" if a1 else " 旧XX") + (" 新OK" if a2 else " 新XX") + " |", qt, "| 模型:", str(res)[:34], "| 旧:", o1, "新:", o2, "| 正确:", gold)
print("=== 匹配前(旧逻辑) 正确 %d/%d ｜ 匹配后(新逻辑) 正确 %d/%d" % (old_ok, len(QS), new_ok, len(QS)))
