"""
boot.py - Safe version that enables filesystem writing
"""
import storage

# Make filesystem writable by CircuitPython
storage.remount("/", readonly=False)
