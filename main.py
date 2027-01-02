from order_book import *
import random

def main():
    users = random.sample(range(1, 101), k=10)

    order_book = OrderBook()
    print(order_book.submit_order(users[0], Order_Type.BUY, 10, 49, Order_Mode.Day))
    print(order_book.submit_order(users[1], Order_Type.SELL, 10, 50, Order_Mode.GTC))
    print(order_book.submit_order(users[2], Order_Type.SELL, 12, 48, Order_Mode.GTC))
    print(order_book)
main()