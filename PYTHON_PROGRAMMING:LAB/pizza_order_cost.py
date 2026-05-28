# Pizza Order Cost Calculator
# Pricing rules:
#   Small pizza: $8 | Large pizza: $12
#   Toppings: $1 each
#   Delivery: $2 for first 5 miles, $1 per mile after that

# --- User Input ---
size = input("Pizza size (small/large): ").strip().lower()
toppings = int(input("Number of extra toppings: "))
distance = float(input("Delivery distance in miles (0 for pickup): "))

# --- Base pizza cost ---
if size == "small":
    base_cost = 8.00
elif size == "large":
    base_cost = 12.00
else:
    print("Invalid size. Please enter 'small' or 'large'.")
    exit()

# --- Toppings cost ---
toppings_cost = toppings * 1.00

# --- Delivery fee ---
if distance == 0:
    delivery_fee = 0.00
elif distance <= 5:
    delivery_fee = 2.00
else:
    delivery_fee = 2.00 + (distance - 5) * 1.00

# --- Total ---
total = base_cost + toppings_cost + delivery_fee

# --- Display result ---
print(f"\n--- Order Summary ---")
print(f"Pizza size   : {size.capitalize()} (${base_cost:.2f})")
print(f"Toppings     : {toppings} x $1.00 = ${toppings_cost:.2f}")
print(f"Delivery fee : ${delivery_fee:.2f} ({distance} miles)")
print(f"--------------------")
print(f"Total cost   : ${total:.2f}")
