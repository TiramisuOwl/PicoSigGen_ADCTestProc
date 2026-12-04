from machine import Pin
from utime import sleep
from math import sin, pi

# Initialize Primary DAC pins
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]

# Initialize Secondary DAC pins (reversed bit order)
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]

def dac1_set_value(value):
    """Set the values for all DAC_1 pins (0 to 255)."""
    for i in range(8):
        if (value & (1 << i)) > 0:
            dac1_pins[i].value(1)
        else:
            dac1_pins[i].value(0)

def dac2_set_value(value):
    """Set the values for all DAC_2 pins (0 to 255).
    Takes into account the reversed order.
    """
    for i in range(8):
        if (value & (1 << (7 - i))) > 0:
            dac2_pins[i].value(1)
        else:
            dac2_pins[i].value(0)

### Square Wave (approximate) - Both DACs ###
print("--- Square Wave ---")
for i in range(5):
    dac1_set_value(255)
    sleep(0.5)
    dac1_set_value(0)
    sleep(0.5)

    dac2_set_value(255)
    sleep(0.5)
    dac2_set_value(0)
    sleep(0.5)

### Triangle Wave (approximate) - Both DACs ###
print("--- Triangle Wave ---")
for i in range(5):
    # Ramp up (primary DAC)
    for t in range(0, 256):
        dac1_set_value(t)
        sleep(0.005)
    # Ramp down (primary DAC)
    for t in range(256, 512):
        dac1_set_value(511 - t)
        sleep(0.005)

    # Ramp up (secondary DAC - same pattern)
    for t in range(0, 256):
        dac2_set_value(t)
        sleep(0.005)
    # Ramp down (secondary DAC)
    for t in range(256, 512):
        dac2_set_value(511 - t)
        sleep(0.005)

### Sine Wave (approximate) - Both DACs ###
print("--- Sine Wave ---")
for i in range(5):
    for t in range(256):
        # Generate sine value -1 to 1
        sine_val = sin(t * 2 * pi / 256)
        # Map to DAC value 0-255
        dac1_val = int(127.5 + 127.5 * sine_val)
        dac2_val = int(127.5 - 127.5 * sine_val)
        # Apply to both DACs (secondary will show reversed pattern)
        dac1_set_value(dac1_val)
        dac2_set_value(dac2_val)
        sleep(0.01)

print("Test 3 complete.")