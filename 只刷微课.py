# -*- coding: utf-8 -*-
"""只刷微课(microCourse)任务点，不提交任何测验。
用法：python 只刷微课.py "课程名关键字"
"""
import os
import sys
import main as m

INI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "学习通刷课.ini")
if not os.path.isfile(INI):
    sys.exit("找不到 学习通刷课.ini，请先从 学习通刷课.ini.example 复制一份并填写 key")

from api.base import Account, Chaoxing, StudyResult

course_keyword = sys.argv[1] if len(sys.argv) > 1 else ""
if not course_keyword:
    sys.exit('用法: python 只刷微课.py "课程名关键字"')

common_cfg, _, _ = m.load_config_from_file(INI)
cx = Chaoxing(account=Account(common_cfg.get("username"), common_cfg.get("password")))
cx.login()
courses = [x for x in cx.get_course_list() if course_keyword in x["title"]]
if not courses:
    sys.exit(f"没找到包含「{course_keyword}」的课程")

for c in courses:
    print("=" * 40)
    print("[课程]", c["title"])
    pts = cx.get_course_point(c["courseId"], c["clazzId"], c["cpi"])["points"]
    left = [p for p in pts if not p.get("has_finished")]
    print("[未完成章节]", len(left))
    ok = fail = skipped = 0
    for p in left:
        jobs, info = cx.get_job_list(c, p)
        micro = [j for j in jobs if j.get("type") == "microcourse"]
        if not micro:
            skipped += 1
            print("  [非微课]", p["title"], "任务类型:", [j.get("type") for j in jobs])
            continue
        for j in micro:
            r = cx.study_microcourse(c, j, info)
            if r == StudyResult.SUCCESS:
                ok += 1
            else:
                fail += 1
                print("  [失败]", p["title"])
    print("[微课] 成功", ok, "失败", fail, "| 非微课章节", skipped)
    pts2 = cx.get_course_point(c["courseId"], c["clazzId"], c["cpi"])["points"]
    left2 = [p for p in pts2 if not p.get("has_finished")]
    print("[剩余未完成]", len(left2))
    for p in left2:
        print("    ", p["title"])
