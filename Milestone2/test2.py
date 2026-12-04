from machine import Pin
from utime import ticks_ms, ticks_diff

# Initialize Primary DAC pins
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]

# Initialize Secondary DAC pins (reversed bit order)
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]

def dac1_set_all(value):
    """Set all primary DAC pins to the same value (0 or 1)."""
    for pin in dac1_pins:
        pin.value(value)

def dac2_set_all(value):
    """Set all secondary DAC pins to the same value (0 or 1)."""
    for pin in dac2_pins:
        pin.value(value)

def while_loop_test():
    """Generate signals using while loop with time control."""
    print("Starting while loop signal generation...")

    # Test primary DAC square wave
    print("--- DAC_1 Square wave ---")
    start_switch = ticks_ms()
    last_switch = start_switch
    # start the signal with a 1
    state = 1

    while True:
        current = ticks_ms()

        # Switch state every 500ms
        if ticks_diff(current, last_switch) >= 500:
            state = 1 - state  # Toggle between 0 and 1
            dac1_set_all(state)
            last_switch = current

        # Stop after 10 seconds for testing
        if ticks_diff(ticks_ms(), start_switch) > 10000 and state == 0:
            break

    # Test secondary DAC square wave
    print("\n--- DAC_2 Square Wave ---")
    start_switch = ticks_ms()
    last_switch = start_switch
    state = 1

    while True:
        current = ticks_ms()

        if ticks_diff(current, last_switch) >= 500:
            state = 1 - state
            dac2_set_all(state)
            last_switch = current

        if ticks_diff(ticks_ms(), start_switch) > 10000 and state == 0:
            break

    print("\nTest completed")

# Run the test
if __name__ == "__main__":
    while_loop_test()
