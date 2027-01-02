# Bizarre Bazaar

A marketplace simulator with a limit order matching engine I'm working on for fun. No AI code, 100% pure training data!

## Features
- Price-time priority matching with partial fills
- Order modes: Day, GTC, IOC, FOK
- Order cancellation

## Quick start
Requires Python 3.14+.

    python -m pytest

## Usage

    users = random.sample(range(1, 101), k=10)

    order_book = OrderBook()
    print(order_book.submit_order(users[0], Order_Type.BUY, 10, 49, Order_Mode.Day))
    print(order_book.submit_order(users[1], Order_Type.SELL, 10, 50, Order_Mode.GTC))
    print(order_book.submit_order(users[2], Order_Type.SELL, 12, 48, Order_Mode.GTC))
    print(order_book)

# output:

    Receipt(order_id=0, status=<Order_Status.RESTING: 1>, trades=[], resting=10)
    Receipt(order_id=1, status=<Order_Status.RESTING: 1>, trades=[], resting=10)
    Receipt(order_id=2, status=<Order_Status.RESTING: 1>, trades=[6 bought 10x$49.00 from 96. Orders 0 and 2 matched], resting=2)
    Last: $49.00 Bid: None Ask: $48.00
    Buy orders:
    Sell orders:
    User 96 placed sell order 2 for 2x$48.00 at 1798864091.0812628 set to expire at 1814416091.0812628
    User 47 placed sell order 1 for 10x$50.00 at 1798864091.081203 set to expire at 1814416091.081203

## Order modes
| Mode | Behavior | Expires |
|------|----------|---------|
| Day  | Rests in the book | After 8 hours |
| GTC  | Rests in the book | After 180 days |
| IOC  | Fills what it can, discards the rest | Immediately |
| FOK  | Fills completely or not at all | Immediately |

## Design
- Max-heap for bids, min-heap for asks
- Cancelled orders are removed lazily
- Trades execute at the resting order's price

## Roadmap
- [ ] CLI
- [ ] Save the book to disk
- [ ] Port the matching engine to C++