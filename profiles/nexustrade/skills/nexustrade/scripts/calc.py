#!/usr/bin/env python3
"""Risk calculators for NexusTrade: the same formulas the Claude notebooks 01-05 use, without Jupyter."""
import argparse

DEFAULT_PORTFOLIOS = [5000.0, 10000.0, 25000.0]
DEFAULT_RISK_PERCENT = 1.0
MINIMUM_RISK_REWARD = 1.5
FIBONACCI_RATIOS = [0.236, 0.382, 0.5, 0.618, 0.786]


def lot(text):
    """Parse SHARES@PRICE, so a buy history can be typed the way it is spoken."""
    shares, price = text.split("@")
    return float(shares), float(price)


def position_size(arguments):
    risk_per_share = abs(arguments.entry - arguments.stop)
    if risk_per_share == 0:
        raise SystemExit("Stop loss cannot equal entry price")
    print("portfolio  risk$     shares  position$   position%")
    for portfolio in arguments.portfolio or DEFAULT_PORTFOLIOS:
        risk_amount = portfolio * arguments.risk_pct / 100
        # Rounding down keeps the real risk at or under the limit; the tiny offset absorbs float error.
        shares = int(risk_amount / risk_per_share + 1e-9)
        value = shares * arguments.entry
        print(f"{portfolio:<10.0f} {risk_amount:<9.2f} {shares:<7d} {value:<11.2f} {value / portfolio * 100:.1f}")
    print(f"risk per share: {risk_per_share:.4f}")


def risk_reward(arguments):
    risk = abs(arguments.entry - arguments.stop)
    if risk == 0:
        raise SystemExit("Stop loss cannot equal entry price")
    for number, target in enumerate(arguments.target, start=1):
        ratio = abs(target - arguments.entry) / risk
        verdict = "meets" if ratio >= MINIMUM_RISK_REWARD else "BELOW"
        print(f"target {number} {target}: R:R {ratio:.2f}:1 ({verdict} {MINIMUM_RISK_REWARD}:1), "
              f"break-even win rate {100 / (1 + ratio):.1f}%")


def breakeven(arguments):
    shares = sum(count for count, _ in arguments.lots)
    cost = sum(count * price for count, price in arguments.lots)
    average = cost / shares
    print(f"entries: {len(arguments.lots)}, shares: {shares:g}, invested: {cost:.2f}, break-even: {average:.4f}")
    if arguments.price is not None:
        value = shares * arguments.price
        print(f"value: {value:.2f}, unrealized: {value - cost:+.2f} ({(value - cost) / cost * 100:+.1f}%)")
    if arguments.add:
        added_shares, added_price = arguments.add
        new_average = (cost + added_shares * added_price) / (shares + added_shares)
        print(f"after buying {added_shares:g} @ {added_price}: average {new_average:.4f}, "
              f"extra capital {added_shares * added_price:.2f}")


def allocation(arguments):
    for item in arguments.position:
        ticker, value = item.split("=")
        percent = float(value) / arguments.portfolio * 100
        print(f"{ticker}: {float(value):.2f} = {percent:.1f}% of portfolio")


def levels(arguments):
    high, low, close = arguments.high, arguments.low, arguments.close
    pivot = (high + low + close) / 3
    print(f"pivot {pivot:.4f}")
    print(f"R1 {2 * pivot - low:.4f}  R2 {pivot + (high - low):.4f}  R3 {high + 2 * (pivot - low):.4f}")
    print(f"S1 {2 * pivot - high:.4f}  S2 {pivot - (high - low):.4f}  S3 {low - 2 * (high - pivot):.4f}")
    span = high - low
    print("fib from high: " + "  ".join(f"{ratio:.1%}={high - ratio * span:.4f}" for ratio in FIBONACCI_RATIOS))
    print("fib from low:  " + "  ".join(f"{ratio:.1%}={low + ratio * span:.4f}" for ratio in FIBONACCI_RATIOS))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)

    size = commands.add_parser("size", help="shares for a fixed risk per trade")
    size.add_argument("--entry", type=float, required=True)
    size.add_argument("--stop", type=float, required=True)
    size.add_argument("--portfolio", type=float, action="append")
    size.add_argument("--risk-pct", type=float, default=DEFAULT_RISK_PERCENT)
    size.set_defaults(run=position_size)

    ratio = commands.add_parser("rr", help="risk/reward per target")
    ratio.add_argument("--entry", type=float, required=True)
    ratio.add_argument("--stop", type=float, required=True)
    ratio.add_argument("--target", type=float, action="append", required=True)
    ratio.set_defaults(run=risk_reward)

    average = commands.add_parser("breakeven", help="average cost of lots written as SHARES@PRICE")
    average.add_argument("lots", type=lot, nargs="+")
    average.add_argument("--price", type=float)
    average.add_argument("--add", type=lot)
    average.set_defaults(run=breakeven)

    weight = commands.add_parser("allocation", help="share of the portfolio per TICKER=VALUE")
    weight.add_argument("--portfolio", type=float, required=True)
    weight.add_argument("position", nargs="+")
    weight.set_defaults(run=allocation)

    pivots = commands.add_parser("levels", help="pivot and Fibonacci levels")
    pivots.add_argument("--high", type=float, required=True)
    pivots.add_argument("--low", type=float, required=True)
    pivots.add_argument("--close", type=float, required=True)
    pivots.set_defaults(run=levels)

    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
