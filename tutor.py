#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, timedelta

DATA_FILE = os.path.expanduser("~/.tutor.json")

VALID_GRADES = ["小学", "初一", "初二", "初三", "高一", "高二", "高三"]


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"students": {}, "lessons": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "students" not in data:
        data["students"] = {}
    if "lessons" not in data:
        data["lessons"] = []
    return data


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_student(args):
    data = load_data()
    name = args.name

    if args.grade not in VALID_GRADES:
        print(f"错误：年级必须是以下之一：{', '.join(VALID_GRADES)}")
        sys.exit(1)

    if name in data["students"]:
        print(f"错误：学生 '{name}' 已存在")
        sys.exit(1)

    data["students"][name] = {
        "grade": args.grade,
        "subject": args.subject,
        "rate": args.rate * 100,
    }
    save_data(data)
    print(f"已添加学生：{name}")
    print(f"年级：{args.grade}")
    print(f"科目：{args.subject}")
    print(f"课时费：{args.rate} 元/小时")


def add_lesson(args):
    data = load_data()
    name = args.name

    if name not in data["students"]:
        print(f"错误：学生 '{name}' 不存在")
        sys.exit(1)

    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        print("错误：日期格式必须是 YYYY-MM-DD")
        sys.exit(1)

    if args.next_date:
        try:
            datetime.strptime(args.next_date, "%Y-%m-%d")
        except ValueError:
            print("错误：下次上课日期格式必须是 YYYY-MM-DD")
            sys.exit(1)

    lesson = {
        "student": name,
        "date": args.date,
        "duration": args.duration,
        "topic": args.topic,
        "notes": args.notes,
        "next_date": args.next_date,
    }
    data["lessons"].append(lesson)
    save_data(data)

    print(f"已为 {name} 记录课时")
    print(f"日期：{args.date}")
    print(f"时长：{args.duration} 分钟")
    print(f"主题：{args.topic}")
    if args.notes:
        print(f"备注：{args.notes}")
    if args.next_date:
        print(f"下次上课：{args.next_date}")


def billing(args):
    data = load_data()
    name = args.name

    if name not in data["students"]:
        print(f"错误：学生 '{name}' 不存在")
        sys.exit(1)

    try:
        year, month = map(int, args.month.split("-"))
    except ValueError:
        print("错误：月份格式必须是 YYYY-MM")
        sys.exit(1)

    student = data["students"][name]
    rate_per_hour = student["rate"]
    total_minutes = 0
    lessons_in_month = []

    for lesson in data["lessons"]:
        if lesson["student"] == name:
            lesson_date = datetime.strptime(lesson["date"], "%Y-%m-%d")
            if lesson_date.year == year and lesson_date.month == month:
                lessons_in_month.append(lesson)
                total_minutes += lesson["duration"]

    total_hours = total_minutes / 60
    total_fee = int(rate_per_hour * total_hours)

    print(f"\n{name} {year}年{month}月 课时账单")
    print("=" * 40)
    print(f"课时费标准：{rate_per_hour // 100} 元/小时")
    print(f"总课时：{total_minutes} 分钟 ({total_hours:.2f} 小时)")
    print(f"总费用：{total_fee // 100} 元 {total_fee % 100:02d} 分")
    print()
    print("明细：")
    for lesson in sorted(lessons_in_month, key=lambda x: x["date"]):
        fee = int(rate_per_hour * (lesson["duration"] / 60))
        print(
            f"  {lesson['date']} {lesson['topic']} "
            f"- {lesson['duration']}分钟 - {fee // 100}元{fee % 100:02d}分"
        )
    print("=" * 40)


def progress(args):
    data = load_data()
    name = args.name

    if name not in data["students"]:
        print(f"错误：学生 '{name}' 不存在")
        sys.exit(1)

    student = data["students"][name]
    student_lessons = [
        lesson for lesson in data["lessons"] if lesson["student"] == name
    ]
    student_lessons.sort(key=lambda x: x["date"])

    total_minutes = sum(lesson["duration"] for lesson in student_lessons)

    print(f"\n{name} 学习进度")
    print("=" * 50)
    print(f"年级：{student['grade']}")
    print(f"科目：{student['subject']}")
    print(f"累计课时：{total_minutes} 分钟 ({total_minutes / 60:.2f} 小时)")
    print(f"上课次数：{len(student_lessons)} 次")
    print()
    print("上课记录：")
    for lesson in student_lessons:
        print(f"  日期：{lesson['date']}")
        print(f"  主题：{lesson['topic']}")
        print(f"  时长：{lesson['duration']} 分钟")
        if lesson["notes"]:
            print(f"  备注：{lesson['notes']}")
        if lesson["next_date"]:
            print(f"  下次上课：{lesson['next_date']}")
        print("  -" * 20)
    print("=" * 50)


def upcoming(args):
    data = load_data()
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)

    today_str = today.strftime("%Y-%m-%d")
    tomorrow_str = tomorrow.strftime("%Y-%m-%d")

    upcoming_lessons = []

    for lesson in data["lessons"]:
        if lesson["next_date"] in (today_str, tomorrow_str):
            upcoming_lessons.append(lesson)

    if not upcoming_lessons:
        print("今明两天没有安排课程")
        return

    print(f"\n今明两天的课程安排")
    print("=" * 40)

    upcoming_lessons.sort(key=lambda x: x["next_date"])

    for lesson in upcoming_lessons:
        date_label = "今天" if lesson["next_date"] == today_str else "明天"
        print(f"{date_label} ({lesson['next_date']}) - {lesson['student']}")

    print("=" * 40)


def main():
    parser = argparse.ArgumentParser(description="家教管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_student_parser = subparsers.add_parser("add-student", help="添加学生")
    add_student_parser.add_argument("name", help="学生姓名")
    add_student_parser.add_argument("--grade", required=True, help="年级")
    add_student_parser.add_argument("--subject", required=True, help="科目")
    add_student_parser.add_argument(
        "--rate", type=int, required=True, help="课时费（元/小时）"
    )
    add_student_parser.set_defaults(func=add_student)

    lesson_parser = subparsers.add_parser("lesson", help="记录课时")
    lesson_parser.add_argument("name", help="学生姓名")
    lesson_parser.add_argument("--date", required=True, help="上课日期 (YYYY-MM-DD)")
    lesson_parser.add_argument(
        "--duration", type=int, required=True, help="上课时长（分钟）"
    )
    lesson_parser.add_argument("--topic", required=True, help="上课主题")
    lesson_parser.add_argument("--notes", default="", help="备注")
    lesson_parser.add_argument("--next-date", help="下次上课日期 (YYYY-MM-DD)")
    lesson_parser.set_defaults(func=add_lesson)

    billing_parser = subparsers.add_parser("billing", help="生成账单")
    billing_parser.add_argument("name", help="学生姓名")
    billing_parser.add_argument("--month", required=True, help="月份 (YYYY-MM)")
    billing_parser.set_defaults(func=billing)

    progress_parser = subparsers.add_parser("progress", help="查看学习进度")
    progress_parser.add_argument("name", help="学生姓名")
    progress_parser.set_defaults(func=progress)

    upcoming_parser = subparsers.add_parser("upcoming", help="查看即将到来的课程")
    upcoming_parser.set_defaults(func=upcoming)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
