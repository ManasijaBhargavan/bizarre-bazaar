from order_book import *
import random

BUY = False
SELL = True

def main():
    users = random.sample(range(1, 101), k=10)
    oid = 0

    order_book = OrderBook()
    assert order_book.submit_order(Order(users[0], oid, BUY, 10, 49, 0, 5)) == []
    oid += 1
    assert order_book.submit_order(Order(users[1], oid, SELL, 10, 50, 1, 5)) == []
    oid += 1
    print(order_book.submit_order(Order(users[2], oid, SELL, 12, 48, 4, 4)))
    print(order_book)
main()