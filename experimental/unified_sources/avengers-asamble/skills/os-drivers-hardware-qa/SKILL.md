---
name: os-drivers-hardware-qa
description: Build hardware compatibility matrix and VM/real-device boot validation for YahVeon OS; use for driver availability, firmware, audio/network/GPU, suspend and installation tests.
---

# OS Drivers and Hardware QA
1. Inventory target CPUs, boot mode, graphics, Wi-Fi, storage, audio, peripherals, suspend/resume, Secure Boot and battery.
2. Check existing upstream kernel/driver/firmware support and redistribution rights before proposing custom drivers.
3. Build an explicit supported/unknown/unsupported matrix by tested hardware model and OS version.
4. Test installation, first boot, network, GPU acceleration, audio, sleep, update and rollback in VM then physical hardware.
5. Keep logs reproducible and distinguish actual test outcomes from web compatibility reports.
6. Escalate failures to OS architect and release QA.
