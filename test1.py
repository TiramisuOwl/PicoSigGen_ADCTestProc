from machine import Pin
from utime import sleep

# Initialize DAC_1 pins 0-7 (pin 0 = LSB, pin 7 = MSB)
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]

# Initialize DAC_2 pins 8-15 (pin 8 = MSB, pin 15 = LSB - reversed!)
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]

def set_dac1_bit(bit_position, state):
    """Set a specific primary DAC bit pin high or low.
    bit_position: 0=LSB (pin 0) to 7=MSB (pin 7)
    """
    if bit_position < 0 or bit_position > 7:
        return
    dac1_pins[bit_position].value(state)

def set_dac2_bit(bit_position, state):
    """Set a specific secondary DAC bit pin high or low.
    bit_position: 0=MSB (pin 8) to 7=LSB (pin 15) - REVERSED order
    """
    if bit_position < 0 or bit_position > 7:
        return
    # Reversed: bit 0 -> pin 8 (MSB), bit 7 -> pin 15 (LSB)
    pin_index = 7 - bit_position
    dac2_pins[pin_index].value(state)

def test_bits(set_dac_bit):
    """Test DAC bits individually for 10 seconds each."""
    print("Testing DAC bits individually...")

    # Set all pins low first
    for pin in range(8):
        set_dac_bit(pin, 0)

    for bit in range(8):
        # Set the target bit high
        set_dac_bit(bit, 1)

        expected_voltage = 3.3 / 256 * (2 ** bit)
        print(f"Bit {bit}: HIGH (expected ~{expected_voltage:.3f}V)")
        sleep(10)

        # Set target bit back to low
        set_dac_bit(bit, 0)

        sleep(0.5)

# Run the tests
if __name__ == "__main__":
    print("=== DAC_1 Test ===")
    test_bits(set_dac1_bit)

    print("\n=== DAC_2 Test ===")
    test_bits(set_dac2_bit)
