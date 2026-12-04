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
    """Set the values for all DAC_2 pins (0 or 255).
    It takes into account the reversed order
    """
    for i in range(8):
        if (value & (1<<(7-i))) > 0:
            dac2_pins[i].value(1)
        else:
            dac2_pins[i].value(0)

"""This test will generate signals with DAC_1 and feed them to ADC_0
The read signals will go through a simple processing and the
processed signal will be output on the second (DAC_2)
"""

## Triangle Wave (approximate) - DAC_1 input, DAC_2 output ###
## w[n] = K(x[n]-x[n-1]) ##
print(f"=== Simple first difference test ===")
print(f"=== Ramp function (without smoothing) ===")
# Store previous value of input x[n-1]
xnm1 = 0.0
K = 100
for i in range(5):
    """Ramp up (DAC_1), read with ADC_0, and output on DAC_2
    """
    # Ramp up (DAC_1)
    for t in range(0, 256):
        dac1_set_value(t)
        adc_val = adc_read_scaled(adc0)
        # Compute first difference and scaled by 1/sampling period
        x = adc_val/16
        # difference are scaled by the time spacing between samples to
        # approximate the derivative (this is how K was set to 100)
        y = K * (x - xnm1)
        # Since the DAC_1 only outputs positive values between 0 and 255, we
        # the signal is shifted (any value below 127.5 represents a negative value
        # in the original signal)
        dac2_set_value(int(127.5 + y))
        # store states of the previous values
        xnm1 = x
        sleep(0.005) # signals are sampled every 5 milseconds approximately
    # Ramp down (primary DAC)
    # steps are similar to the ones above
    for t in range(256, 512):
        dac1_set_value(511 - t)
        adc_val = adc_read_scaled(adc0)
        x = adc_val/16
        y = K * (x - xnm1)
        dac2_set_value(int(127.5 + y))
        xnm1 = x
        sleep(0.005)

## We cascade the output of the system described above (w[n] = K(x[n]-x[n-1]))
## to another system by the following difference equation:
## y[n] = (1 - alpha)*w[n] + alpha*y[n-1] ##
print(f"=== Ramp function (with smoothing) ===")
# Store previous value of output y[n-1]
xnm1 = 0.0
ynm1 = 0.0
alpha = 0.95
## Other alpha values to be tested
# alpha = 0.8
# alpha = 0.99
for i in range(5):
    """Ramp up (DAC_1), read with ADC_0, and output on DAC_2
    """
    # Ramp up (DAC_1)
    for t in range(0, 256):
        dac1_set_value(t)
        adc_val = adc_read_scaled(adc0)
        # difference are scaled by the time spacing between samples to
        # approximate the derivative (this is how K was set to 100)
        x = adc_val/16
        # input signal passes thorugh the first system w[n] = (x[n]-x[n-1])*K
        # * denotes multiplication here (not convolution).
        w = (x - xnm1)*K
        # Output w[n] of first system passes through the secodn system
        # y[n] = (1 -alpha)*w[n] + alpha*y[n-1]
        y = (1-alpha) * w + alpha * ynm1
        # Since the DAC_1 only outputs positive values between 0 and 255, we
        # the signal is shifted (nay value below 127.5 represents a negative value
        # in the original signal)
        dac2_set_value(int(127.5 + y))
        # update x[n-1] and y[n-1] for next step
        xnm1 = x
        ynm1 = y
        sleep(0.005)
    # Ramp down (primary DAC)
    for t in range(256, 512):
        dac1_set_value(511 - t)
        adc_val = adc_read_scaled(adc0)
        x = adc_val/16
        w = (x - xnm1)*K
        y = (1-alpha) * w + alpha * ynm1
        dac2_set_value(int(127.5 + y))
        xnm1 = x
        ynm1 = y
        sleep(0.005)

### Sine Wave (approximate difference) ###
print(f"=== Simple first difference test ===")
print(f"=== Sinusoidal function (with smoothing) ===")
xnm1 = 0.0 # store previous input x[n-1]
ynm1 = 0.0 # store previous output y[n-1]
alpha = 0.95
for i in range(5):
    for t in range(256):
        # Generate sine value 0-1
        sine_val = sin(t * 2 * pi / 256)
        # Map to DAC value 0-255
        dac1_val = int(127.5 + 127.5 * sine_val)
        dac1_set_value(dac1_val)
        # Compute first difference and scaled by 1/sampling period
        adc_val = adc_read_scaled(adc0)
        x = adc_val/16
        # Note the
        y = (1-alpha)*(x - xnm1)*32 + alpha*ynm1
        dac2_set_value(int(127.5 + y))
        # update previous values for x[n-1] and y[n-1]
        xnm1 = x
        ynm1 = y
        sleep(0.01)

### Amplitude modulation (approximate) - Both DACs ###
print(f"=== Amplitude modulation test ===")
print(f"=== Carrier freq is 5 times the signal frequency ===")
for i in range(5):
    for t in range(256):
        # Generate sine value 0-1
        sine_val = sin(t * 2 * pi / 256)
        # Generate carrier value 0-1
        carrier_val = sin(t * 10 * pi / 256)
        # Map to DAC value 0-255
        dac1_val = int(127.5 + 127.5 * sine_val)
        dac1_set_value(dac1_val)
        # Compute first difference and scaled by 1/sampling period
        adc_val = adc_read_scaled(adc0)
        x = adc_val/4096
        y = x * carrier_val * 127
        dac2_set_value(int(127.5 + y))
        sleep(0.01)

### Sine Wave (approximate difference) ###
print(f"=== Simple first difference test ===")
print(f"=== Sinusoidal function (with smoothing) ===")
xnm1 = 0.0 # store previous input x[n-1]
ynm1 = 0.0 # store previous output y[n-1]
alpha = 0.95
for i in range(5):
    for t in range(256):
        # Generate sine value 0-1
        sine_val = sin(t * 2 * pi / 256)
        # Map to DAC value 0-255
        dac1_val = int(127.5 + 127.5 * sine_val)
        dac1_set_value(dac1_val)
        # Compute first difference and scaled by 1/sampling period
        adc_val = adc_read_scaled(adc0)
        x = adc_val/16
        # Note the
        y = (1-alpha)*(x - xnm1)*32 + alpha*ynm1
        dac2_set_value(int(127.5 + y))
        # update previous values for x[n-1] and y[n-1]
        xnm1 = x
        ynm1 = y
        sleep(0.01)

### Amplitude modulation (approximate) - Both DACs ###
## Modified to modulate with a sawtooth wave instead of a sine wave ##
print(f"=== Amplitude modulation test ===")
print(f"=== Carrier freq is 5 times the signal frequency ===")
for i in range(5):
    ### Sawtooth Wave (approximate) - Both DACs - LM ###
    ## Ramp up (DAC_1), read with ADC_0, modulate with carrier and output on DAC_2
    for t in range(0, 256):
        # Generate DAC_1 value like before (sine wave) - LM
        sine_val = sin(t * 2 * pi / 256)
        dac1_val = int(127.5 + 127.5 * sine_val)
        dac1_set_value(dac1_val)
        # Carrier is a sawtooth wave with 5 times the frequency of the signal - LM
        # Modulating to ensure the carrier does not exceed the DAC_2 range (0-255) - LM
        carrier_val = t*5 % 256
        # Compute first difference and scaled by 1/sampling period
        adc_val = adc_read_scaled(adc0)
        x = adc_val/4096
        y = x * carrier_val
        dac2_set_value(int(127.5 + y))
        sleep(0.01)
