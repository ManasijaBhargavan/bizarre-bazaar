# Added Changelog
So apparently a Readme is supposed to be useful instead just a brain dump, so I've moved all that stuff over here

# Features & bugfixes
Fixed bug where latest was fulfilled first over earliest and a few off by one and quiet logic errors in the matching and popping logic

I moved oid and timestamp generation to within the order book so a user cant fake a earlier time, and can receive the order id in case they want to cancel.

The order book must start empty. No more history backlog. Every time you submit an order, you will get a receipt containing the order id, order status (resting in order book, fulfilled, or cancelled). Order submission no longer requires an object, you submit fields and the order book handles creation of order object. This includes uid, type (buy/sell), quantity, price, and mode.

Mode is my biggest divergence thus far. Real exchanges do not have a precise TTL, instead there's Day (cancel EOD), GTC (Good till cancel, expires 180 days or when cancelled), IOC (Immediate or cancel, partial fullfillment allowed, but never submitted to order book), and FOK (Fill or kill, partial fullfillment not allowed, and never submitted to order book either).

With this, I've completed a order matching engine with modes and cancellation.

My next goal is a CLI with a common order book saved to disk. This will allow order book permanence and set up for allowing multiple users to submit trades to the same order book

# bizarre-bazaar
A small little project marketplace simulator I'm working on for fun. I'll add a roadmap as I solidify my ideas, and specifications as I write the code.

# Brainstorming
I'll create an object for an order that stores the number of shares, bid/ask, listing time, and TTL. I'll keep buy orders and sell orders as the same object unless there's a reason to separate them.

Since every buyer must be matched with the best seller at or below their bid, and every seller must be matched with the best buyer at or above their ask, at any time, the automaated broker cares only about the highest bid and the lowest ask, so I'll use a max heap for buyers and min heap for sellers.

Partial fullfillments will be done just like in real life until an order is fulfilled.

If two bids are the same, or two asks are the same, the older order will be prioritized. I'll now be using order modes (Day, GTC, IOC, FOK)
For now I'll require orders to be in whole numbers of shares and have positive prices, but this will change when I implement fractional shares and a commodities market

Things to keep in mind: Need to add optional limit field to order, and check current market price. I need to consider how to process an order cancellation when I implement that later. And finally, I need to think about how to implement a theoretical spread as a function of trading volume and volatility

Current market price seems to be the the most recently executed trade, so I'll save that in the order book.

I currently take user ids and order ids. I'm considering generating order ids inside of order book

I'll start core logic in Python for now, and likely migrate the backend to C++ later

No AI code in this repo. 100% pure training data!