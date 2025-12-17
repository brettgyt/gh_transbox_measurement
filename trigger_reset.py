"""
Trigger a hard reset to make boot.py run
"""
import microcontroller

print("Triggering hard reset in 2 seconds...")
print("boot.py will run after reset...")

import time
time.sleep(2)

# Hard reset the board
microcontroller.reset()
