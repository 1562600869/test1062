import argparse
import re
import sys

from minerals import (
    MINERALS,
    QUALITIES,
    cmd_add,
    cmd_exchange,
    cmd_stats,
    cmd_showcase,
    cmd_search,
)


def parse_weight(weight_str):
    match = re.match(r"(\d+)", weight_str)
    if not match:
        raise ValueError(f"重量格式错误: {weight_str}，例如: 520 克")
    return int(match.group(1))


def build_parser():
    parser = argparse.ArgumentParser(description="矿物晶体收藏管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="添加新藏品")
    add_parser.add_argument("name", help="藏品名称")
    add_parser.add_argument("--mineral", required=True, choices=MINERALS,
                           help=f"矿物种类: {', '.join(MINERALS)}")
    add_parser.add_argument("--origin", required=True, help="产地")
    add_parser.add_argument("--quality", required=True, choices=QUALITIES,
                           help=f"品质: {', '.join(QUALITIES)}")
    add_parser.add_argument("--weight", required=True, help="重量，例如: 520 克")
    add_parser.add_argument("--purchase-price", required=True, type=int,
                           help="购买价格（整数分）")

    exchange_parser = subparsers.add_parser("exchange", help="交换藏品")
    exchange_parser.add_argument("out_id", type=int, help="换出藏品的 ID")
    exchange_parser.add_argument("in_name", help="换入藏品的名称")
    exchange_parser.add_argument("--mineral", required=True, choices=MINERALS,
                                help=f"矿物种类: {', '.join(MINERALS)}")
    exchange_parser.add_argument("--origin", required=True, help="产地")
    exchange_parser.add_argument("--quality", required=True, choices=QUALITIES,
                                help=f"品质: {', '.join(QUALITIES)}")
    exchange_parser.add_argument("--weight", required=True, help="重量，例如: 520 克")
    exchange_parser.add_argument("--partner", required=True, help="交换对象")
    exchange_parser.add_argument("--date", required=True, help="交换日期，格式: 2024-03-20")

    subparsers.add_parser("stats", help="统计信息")

    subparsers.add_parser("showcase", help="展示 Top5 估值最高的藏品")

    search_parser = subparsers.add_parser("search", help="按矿物名或产地搜索")
    search_parser.add_argument("keyword", help="搜索关键词")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "add":
            weight = parse_weight(args.weight)
            cmd_add(
                name=args.name,
                mineral=args.mineral,
                origin=args.origin,
                quality=args.quality,
                weight=weight,
                purchase_price=args.purchase_price,
            )
        elif args.command == "exchange":
            weight = parse_weight(args.weight)
            cmd_exchange(
                out_id=args.out_id,
                in_name=args.in_name,
                mineral=args.mineral,
                origin=args.origin,
                quality=args.quality,
                weight=weight,
                partner=args.partner,
                date=args.date,
            )
        elif args.command == "stats":
            cmd_stats()
        elif args.command == "showcase":
            cmd_showcase()
        elif args.command == "search":
            cmd_search(args.keyword)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
