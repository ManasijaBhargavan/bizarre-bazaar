# bizarre-bazaar
A small little project marketplace simulator I'm working on for fun. I'll add a roadmap as I solidify my ideas, and specifications as I write the code.

# Brainstorming
I'll create an object for an order that stores the number of shares, bid/ask, listing time, and TTL. I'll keep buy orders and sell orders as the same object unless there's a reason to separate them.

Since every buyer must be matched with the best seller at or below their bid, and every seller must be matched with the best buyer at or above their ask, at any time, the automaated broker cares only about the highest bid and the lowest ask, so I'll use a max heap for buyers and min heap for sellers.

Partial fullfillments will be done just like in real life until an order is fulfilled.

If two bids are the same, or two asks are the same, the older order will be prioritized. If time > list time + TTL, the order is popped without being fulfilled.

For now I'll require orders to be in whole numbers of shares and have positive prices, but this will change when I implement fractional shares and a commodities market

Things to keep in mind: Need to add optional limit field to order, and check current market price. I need to consider how to process an order cancellation when I implement that later. And finally, I need to think about how to implement a theoretical spread as a function of trading volume and volatility

Current market price seems to be the the most recently executed trade, so I'll save that in the order book.

I currently take user ids and order ids. I'm considering generating order ids inside of order book

I'll start core logic in Python for now, and likely migrate the backend to C++ later

No AI code in this repo. 100% pure training data!