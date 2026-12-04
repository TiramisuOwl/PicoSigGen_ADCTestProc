from machine import Pin, ADC
from utime import sleep

from math import sin, pi

# Initialize components
adc0 = ADC(Pin(26))

# Initialize DAC_1 pins 0-7 (pin 0 = LSB, pin 7 = MSB)
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]
# Initialize DAC_2 pins 8-15 (pin 8 = MSB, pin 15 = LSB - reversed!)
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]

def adc_read_scaled(channel_adc):
    """Read ADC value scaled to 12-bit (0-4095)."""
    raw = channel_adc.read_u16() # Reads 0-65535 but actual ADC is 12-bit
    return raw >> 4

def dac1_set_value(value):
    """Set the values for all DAC_1 pins (0 or 255)."""
    for i in range(8):
        if (value & (1<<i)) > 0:
            dac1_pins[i].value(1)
        else:
            dac1_pins[i].value(0)

def dac2_set_value(value):
    """Set the values for all DAC_2 pins (0 or 255)."""
    """It takes into account the reversed order"""
    for i in range(8):
        if (value & (1<<(7-i))) > 0:
            dac2_pins[i].value(1)
        else:
            dac2_pins[i].value(0)

"""This test will generate signals with DAC_1 and feed them to ADC_0
The read signals will be the output by the second (DAC_2)
"""
### Square Wave (approximate) - Both DACs ###
for i in range(5):
    dac1_set_value(255)
    adc_val = adc_read_scaled(adc0)
    dac2_set_value(adc_val//16)
    sleep(0.5)
    dac1_set_value(0)
    adc_val = adc_read_scaled(adc0)
    dac2_set_value(adc_val//16)
    sleep(0.5)

sleep(1)  # Pause before next test - LM

### Triangle Wave (approximate) - Both DACs ###
for i in range(5):
## Ramp up (DAC_1), read with ADC_0, and output on DAC_2
    # Ramp up (DAC_1)
    for t in range(0, 256):
        dac1_set_value(t)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val//16)
        sleep(0.005)
    # Ramp down (primary DAC)
    for t in range(256, 512):
        dac1_set_value(511 - t)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val//16)
        sleep(0.005)

sleep(1)  # Pause before next test - LM

### Sawtooth Wave (approximate) - Both DACs - LM ###
for i in range(5):
## Ramp up (DAC_1), read with ADC_0, and output on DAC_2
    # Ramp up (DAC_1)
    for t in range(0, 256):
        dac1_set_value(t)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val//16)
        sleep(0.005)
    # No ramp down for sawtooth, just reset to 0 - LM
    dac1_set_value(0)

sleep(1)  # Pause before next test - LM

### Sine Wave (approximate) - Both DACs ###
for i in range(5):
    for t in range(256):
        # Generate sine value 0-1
        sine_val = sin(t * 2 * pi / 256)
        # Map to DAC value 0-255
        dac1_val = int(127.5 + 127.5 * sine_val)
        # Apply to both DACs (secondary will show reversed pattern)
        dac1_set_value(dac1_val)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val//16)
        sleep(0.01)