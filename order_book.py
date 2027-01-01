import heapq

class Order:
    def __init__(self, uid, oid, type, num_shares, price, timestamp, TTL=None):
        if(not isinstance(type, bool)):
            raise TypeError("Type field must be boolean, False if buy, True if sell")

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
        self.timestamp = timestamp * (-1 + 2 * type)
        self.TTL = TTL

    def is_valid(self, timestamp):
        if(not isinstance(timestamp, (int, float))):
            raise TypeError("Timestamp must be a number")
        
        return timestamp <= abs(self.timestamp) + self.TTL

    def __eq__(self, other):
        return self.price == other.price and (self.type != other.type or self.timestamp == other.timestamp)

    def __lt__(self, other):
        return self.price < other.price or (self.price == other.price and self.type == other.type and self.timestamp < other.timestamp)

    def __le__(self, other):
        return self == other or self < other

    def __repr__(self):
        expiry = f" set to expire at {self.timestamp + self.TTL}"
        otype = "sell" if self.type else "buy"
        if(self.TTL == None):
            expiry = ""
        return f"User {self.uid} placed {otype} order {self.oid} for {self.num_shares}x${self.price:,.2f} at {self.timestamp}" + expiry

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
    def __init__(self, orders, cancellations):
        self.sell_heap = heapq.heapify([order for order in orders if order.type])
        self.buy_heap = heapq.heapify_max([order for order in orders if not order.type])
        self.cancelled = {order.oid : order.oid in cancellations for order in orders}
        self.time = max([order.timestamp for order in orders])
        self.last_sale = -1
        return self.complete_trades()

    def __init__(self):
        self.sell_heap = []
        self.buy_heap = []
        self.cancelled = {}
        self.time = 0
        self.last_sale = -1

    def get_price(self):
        if(self.last_sale < 0 and len(self.sell_heap) == 0):
            return 0
        return self.last_sale if self.last_sale >= 0 else self.sell_heap[0].price

    def update_time(self, time):
        self.time = time

    def complete_trades(self):
        completed_trades = []
        while(True):

            if(len(self.buy_heap) < 1 or len(self.sell_heap) < 1):
                break

            buy = self.buy_heap[0]
            sell = self.sell_heap[0]
            if(self.cancelled[sell.oid] or not sell.is_valid(self.time) or sell.num_shares == 0):
                heapq.heappop(self.sell_heap)
                self.cancelled.pop(sell.oid, None)
                continue

            if(self.cancelled[buy.oid] or not buy.is_valid(self.time) or buy.num_shares == 0):
                heapq.heappop_max(self.buy_heap)
                self.cancelled.pop(buy.oid, None)
                continue

            if(buy >= sell):
                buy_ts = abs(buy.timestamp)
                sell_ts = abs(sell.timestamp)
                bool_arr = [buy_ts < sell_ts, buy_ts > sell_ts, buy_ts == sell_ts]
                price = sum(x * y for x, y in zip([buy.price, sell.price, (buy.price + sell.price)/2], bool_arr))
                trade = Trade(buy.uid, sell.uid, buy.oid, sell.oid, min(buy.num_shares, sell.num_shares), price)
                self.last_sale = price

                buy.num_shares -= trade.num_shares
                sell.num_shares -= trade.num_shares

                completed_trades.append(trade)

                continue

            break

        return completed_trades


    def submit_order(self, order):
        if(not isinstance(order, Order)):
            raise TypeError("Order book only takes Order objects")
        if(order.type):
            heapq.heappush(self.sell_heap, order)
        else:
            heapq.heappush_max(self.buy_heap, order)
        self.time = max(self.time, order.timestamp)
        self.cancelled[order.oid] = False
        return self.complete_trades()

        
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