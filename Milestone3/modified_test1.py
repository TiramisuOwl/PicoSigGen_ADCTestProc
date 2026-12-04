from machine import Pin, ADC
from utime import sleep
import numpy as np
import pandas as pd


# Initialize ADC channels
adc0 = ADC(Pin(26))  # GPIO26 = ADC0
adc1 = ADC(Pin(27))  # GPIO27 = ADC1
adc2 = ADC(Pin(28))  # GPIO28 = ADC2

# Initialize DAC_1 pins 0-7 (pin 0 = LSB, pin 7 = MSB)
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]


def adc_read_scaled(channel_adc):
    """Read ADC value scaled to 12-bit (0-4095)."""
    raw = channel_adc.read_u16()  # Reads 0-65535 but actual ADC is 12-bit
    return raw >> 4

def dac1_set_value(value):
    """Set the values for all DAC_1 pins (0 to 255)."""
    for i in range(8):
        if (value & (1 << i)) > 0:
            dac1_pins[i].value(1)
        else:
            dac1_pins[i].value(0)

def test_adc_channels():
    """Test each ADC channel with known DAC_1-generated voltages."""
    print("Testing ADC channels with DAC_1-generated signals...")

    test_values = [0, 1, 2, 4, 8, 16, 32, 64, 128, 255]  # DAC_1 values to test
    pin_names = ['J5', 'J7', 'J8']

    all_channel_values = [] # LM

    for ch, adc in enumerate([adc0, adc1, adc2]):
        print(f"\n=== ADC Channel {ch} (GPIO{26 + ch}) ===")
        print(f"Connect J1 pin to {pin_names[ch]}")
        sleep(10)  # You have 10 seconds to connect the pins
        print("Starting test")

        read_values = [] # LM
        for dac1_val in test_values:
            # LM - Modify the code to take 10 ADC readings from the same voltage level and store them in a list
            i = 0
            dac1_read_values = []
            for i in range(10):
                # Set DAC_1 to requested value
                dac1_set_value(dac1_val)
                sleep(0.5)  # Leave some time to stabilize
                # Read ADC value
                adc_val = adc_read_scaled(adc)
                sleep(1)  # Time to read value
                dac1_read_values.append(adc_val)
                # Calculate expected DAC_1 voltage
                voltage = 3.3 * dac1_val / 256

            # LM - This now only prints the last read value
            print(f"  DAC_1 0x{dac1_val:02X} ({voltage:.2f}V): ADC read = {adc_val} (Expected {dac1_val * 16})")

            read_values.append(dac1_read_values)
        all_channel_values.append({'Test Values': test_values, 'ADC Values': read_values})
    # Return DAC_1 to 0
    dac1_set_value(0)
    # LM - Take our list and print so we can have these values (mip does not support csv or pandas)
    df_adc_values = {'Channels': ['adc0', 'adc1', 'adc2'], 'Values': all_channel_values}
    print(df_adc_values)

# Run the test
if __name__ == "__main__":
    choice = input("Do you want to test the ADC channels? (y/n): ")
    if choice.lower() == 'y':
        test_adc_channels()
    else:
        print("ADC channel test skipped. Setting ADC channels to 0")
        for ch, adc in enumerate([adc0, adc1, adc2]):
            dac1_val = 0
            dac1_set_value(dac1_val)
            sleep(0.5)  # Leave some time to stabilize
            # Read ADC value
            adc_val = adc_read_scaled(adc)
            sleep(1)  # Time to read value
            # Calculate expected DAC_1 voltage
            voltage = 0
            # LM - This now only prints the last read value
            print(f"  DAC_1 0x{dac1_val:02X} ({voltage:.2f}V): ADC read = {adc_val} (Expected {dac1_val * 16})")