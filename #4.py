# Set bits 0-6 LOW, and lock pin 7 (MSB) HIGH
for pin in range(7):
    set_dac1_bit(pin, 0)
set_dac1_bit(7, 1)

print("=== DAC_1 Step 4 (Pin 7 locked HIGH) ===")
for bit in range(7):
    set_dac1_bit(bit, 1)
    expected = (3.3 / 256) * (128 + (2 ** bit))
    print(f"Bit 7 + Bit {bit}: HIGH (expected ~{expected:.3f}V)")
    sleep(10)
    set_dac1_bit(bit, 0)
    sleep(0.5)

# Clean up: turn pin 7 back LOW when finished
set_dac1_bit(7, 0)
print("Step 4 complete.")