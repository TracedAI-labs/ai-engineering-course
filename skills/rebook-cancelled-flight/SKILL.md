---
name: rebook-cancelled-flight
description: Paperplane Air's procedure for moving a passenger off a cancelled flight onto another one, protecting any onward connection. Use when a passenger reports a cancelled flight or asks to be moved to a different flight.
---

# Rebook a cancelled flight

Follow these steps in order. Do not skip ahead to rebooking.

1. **Look up the booking first.** Call `get_booking` with the passenger's booking
   code. Note the flight, the fare (cabin), and whether there is a `connection`.
2. **Protect the onward connection first.** If the booking has a connection, only
   consider flights that land at least 90 minutes before the connection departs.
   Example: a connection departing 21:15 needs an arrival of 19:45 or earlier.
3. **Keep the same cabin.** Offer seats in the cabin the passenger already paid
   for (the booking's `fare`). Do not upgrade or downgrade.
4. **Offer the alternatives with times.** Search the same route and date, drop
   cancelled flights and flights that fail step 2, and list what is left with
   departure time, arrival time and free seats. If you left a flight out because
   of the connection, say so.
5. **Never rebook without the passenger's explicit yes.** Call `rebook` only after
   the passenger has confirmed a specific flight and seat in their own words. A
   request such as "please rebook me" is not a yes to a particular flight.
6. **If no flight protects the connection, hand over to a human.** Do not rebook
   onto a flight that misses the connection. Tell the passenger a person at the
   Paperplane Air service desk will take over, and why.
