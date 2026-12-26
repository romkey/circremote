# SPDX-FileCopyrightText: 2026 John Romkey
#
# SPDX-License-Identifier: CC0-1.0

import os
import time

import storage

try:
    import dualbank
except ImportError:
    dualbank = None


def storage_is_extended():
    """Check whether CIRCUITPY is using the second firmware partition.

    There's no direct way to ask. dualbank.flash() checks for extended storage
    before it looks at its arguments, so calling it without the required buffer
    always fails before writing anything: RuntimeError if storage is extended,
    TypeError if dualbank is usable.
    """
    try:
        dualbank.flash()
    except TypeError:
        return False
    except RuntimeError:
        return True


def main():
    if dualbank is None:
        print("This board's CircuitPython build does not support dualbank.")
        print("Nothing was changed.")
        return

    if not storage_is_extended():
        print("This device is already set up for dualbank.")
        print("Nothing was changed.")
        return

    stat = os.statvfs("/")
    print("CIRCUITPY is extended over the second firmware partition.")
    print(f"Current filesystem size: {stat[1] * stat[2] // 1024} KB")

    if "{{ erase }}" != "yes":
        print("Not erasing. Using dualbank requires reformatting CIRCUITPY, which")
        print("deletes ALL files, including settings.toml, and makes it smaller.")
        print("Back up the device, then run:")
        print("  circremote DEVICE enable-dualbank yes")
        return

    print("Erasing ALL files, including settings.toml, and reformatting.")
    print("The device will restart. WiFi and Web Workflow will stay offline until")
    print("settings.toml is restored.")
    # erase_filesystem() drops USB right away, so let the output get out first
    time.sleep(1)
    storage.erase_filesystem(extended=False)


main()
