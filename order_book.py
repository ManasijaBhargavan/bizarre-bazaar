import heapq
import time
from enum import Enum
from collections import deque
from dataclasses import dataclass

class Order_Type(Enum):
    BUY = 1
    SELL = 2

class Order_Mode(Enum):
    GTC = 1
    Day = 2
    IOC = 3
    FOK = 4

class Order_Status(Enum):
    RESTING = 1
    FILLED = 2
    CANCELLED = 3

@dataclass
class Receipt:
    order_id: int
    status: Order_Status
    trades: list[Trade]
    resting: int

class Order:
    def __init__(self, uid, oid, type, num_shares, price, mode, timestamp, TTL=None):
        if(not isinstance(type, Order_Type)):
            raise TypeError("Type field must be Order_Type")

        if(not isinstance(num_shares, int)):
            raise TypeError("Num_shares must be whole number")
        
        if(num_shares <= 0):
            raise ValueError("Negative and zero orders not allowed")

        if(price < 0):
            raise ValueError("Bid/ask must be positive")

        if(not isinstance(timestamp, (int, float))):
            raise TypeError("Timestamp must be a number")

        if(not isinstance(TTL, (int, float))):
            raise TypeError("TTL must be a number")

        self.uid = uid
        self.oid = oid
        self.type = type
        self.num_shares = num_shares
        self.price = price
        self.mode = mode
        self.timestamp = timestamp if type == Order_Type.SELL else timestamp * -1
        # 1, 2, 3
        # 
        self.TTL = TTL

    def is_valid(self, timestamp):
        if(not isinstance(timestamp, (int, float))):
            raise TypeError("Timestamp must be a number")
        
        return timestamp <= abs(self.timestamp) + self.TTL

    def match(self, other):
        return self.type == Order_Type.BUY and other.type == Order_Type.SELL and self >= other or self.type == Order_Type.SELL and other.type == Order_Type.BUY and self <= other

    def __eq__(self, other):
        return self.price == other.price and (self.type != other.type or self.timestamp == other.timestamp)

    def __lt__(self, other):
        return self.price < other.price or (self.price == other.price and self.type == other.type and self.timestamp < other.timestamp)

    def __le__(self, other):
        return self == other or self < other

    def __repr__(self):
        expiry = f" set to expire at {abs(self.timestamp) + self.TTL}"
        otype = "sell" if (self.type == Order_Type.SELL) else "buy"
        if(self.TTL == None):
            expiry = ""
        return f"User {self.uid} placed {otype} order {self.oid} for {self.num_shares}x${self.price:,.2f} at {abs(self.timestamp)}" + expiry

class Trade:
    def __init__(self, buyer_uid, seller_uid, buy_oid, sell_oid, num_shares, price):
        self.buyer_uid = buyer_uid
        self.seller_uid = seller_uid
        self.buy_oid = buy_oid
        self.sell_oid = sell_oid
        self.num_shares = num_shares
        self.price = price

    def __repr__(self):
        return f"{self.buyer_uid} bought {self.num_shares}x${self.price:,.2f} from {self.seller_uid}. Orders {self.buy_oid} and {self.sell_oid} matched"

class OrderBook:
    def __init__(self):
        self.sell_heap = []
        self.buy_heap = []
        self.cancelled = {}
        self.time = time.time()
        self.last_sale = -1
        self.oid = 0

    def get_price(self):
        if(self.last_sale < 0 and len(self.sell_heap) == 0):
            return 0
        return self.last_sale if self.last_sale >= 0 else self.sell_heap[0].price

    def update_time(self, time):
        self.time = time

    def complete_trades(self, immediate=None):
        completed_trades = []
        while(True):

            #if(len(self.buy_heap) + (0 if immediate is None or immediate.type == Order_Type.SELL else 1) < 1 or len(self.sell_heap) + (0 if immediate is None or immediate.type == Order_Type.BUY else 1) < 1):
            #    break

            if(len(self.sell_heap) > 0 and (self.cancelled[self.sell_heap[0].oid] or not self.sell_heap[0].is_valid(self.time) or self.sell_heap[0].num_shares == 0)):
                self.cancelled.pop(heapq.heappop(self.sell_heap).oid, None)
                continue

            if(len(self.buy_heap) > 0 and (self.cancelled[self.buy_heap[0].oid] or not self.buy_heap[0].is_valid(self.time) or self.buy_heap[0].num_shares == 0)):
                self.cancelled.pop(heapq.heappop_max(self.buy_heap).oid, None)
                continue

            buy = immediate if immediate is not None and immediate.type == Order_Type.BUY else self.buy_heap[0] if len(self.buy_heap) > 0 else None
            sell = immediate if immediate is not None and immediate.type == Order_Type.SELL else self.sell_heap[0] if len(self.sell_heap) > 0 else None

            if(buy and sell and buy >= sell):
                buy_ts = abs(buy.timestamp)
                sell_ts = abs(sell.timestamp)
                bool_arr = [buy_ts < sell_ts, buy_ts > sell_ts, buy_ts == sell_ts]
                price = sum(x * y for x, y in zip([buy.price, sell.price, (buy.price + sell.price)/2], bool_arr))
                trade = Trade(buy.uid, sell.uid, buy.oid, sell.oid, min(buy.num_shares, sell.num_shares), price)
                self.last_sale = price

                buy.num_shares -= trade.num_shares
                sell.num_shares -= trade.num_shares

                completed_trades.append(trade)

                immediate = None if immediate is not None and immediate.num_shares == 0 else immediate

                continue

            break

        return completed_trades

    def handle_immediate(self, order):

        visitQ = deque()
        visitH = self.sell_heap if order.type == Order_Type.BUY else self.buy_heap

        if(len(visitH) < 1):
            return []

        visitQ.append(0)

        eligible_shares = 0
        required_shares = order.num_shares if order.mode == Order_Mode.FOK else 1

        while(visitQ):
            idx = visitQ.popleft()
            if(order.match(visitH[idx])):
                eligible_shares += visitH[idx].num_shares if not (self.cancelled[visitH[idx].oid] or not visitH[idx].is_valid()) else 0
                if(2 * idx + 2 < len(visitH)):
                    visitQ.append(2 * idx + 1)
                    visitQ.append(2 * idx + 2)
                elif(2 * idx + 1 < len(visitH)):
                    visitQ.append(2 * idx + 1)
            if(eligible_shares >= required_shares):
                return self.complete_trades(order)

        return []


    def submit_order(self, uid, type, quantity, price, mode):
        TTL = 8 * 3600 * (mode == Order_Mode.Day) + 180 * 24 * 3600 * (mode == Order_Mode.GTC)
        order = Order(uid, self.oid, type, quantity, price, mode, time.time(), TTL)
        self.time = time.time()
        self.oid += 1
        if(order.TTL == 0):
            trades = self.handle_immediate(order)
            status = Order_Status.FILLED if order.num_shares == 0 else Order_Status.CANCELLED
            return Receipt(order.oid, status, trades, 0)
        if(order.type == Order_Type.SELL):
            heapq.heappush(self.sell_heap, order)
        else:
            heapq.heappush_max(self.buy_heap, order)
        self.cancelled[order.oid] = False
        trades = self.complete_trades()
        status = Order_Status.FILLED if order.num_shares == 0 else Order_Status.RESTING
        return Receipt(order.oid, status, trades, order.num_shares)

        
    def cancel(self, oid):
        if(oid not in self.cancelled or self.cancelled[oid] == True):
            return False
        self.cancelled[oid] = True
        return True

    def __repr__(self):
        ret_str = f"Last: {f'${self.last_sale:,.2f}' if self.last_sale >= 0 else None} Bid: {f'${self.buy_heap[0].price:,.2f}' if len(self.buy_heap) > 0 else None} Ask: {f'${self.sell_heap[0].price:,.2f}' if len(self.sell_heap) > 0 else None}\nBuy orders:\n"
        for buy in self.buy_heap:
            ret_str += "CANCELLED " if self.cancelled[buy.oid] else ""
            ret_str += (f"{buy}\n")
        
        ret_str += "Sell orders:\n"
        for sell in self.sell_heap:
            ret_str += "CANCELLED " if self.cancelled[sell.oid] else ""
            ret_str += (f"{sell}\n")
        
        return ret_str