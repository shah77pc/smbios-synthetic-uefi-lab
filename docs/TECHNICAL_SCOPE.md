# Technical scope

This repository collects a local experimental UEFI application and an offline synthetic SMBIOS table generator. It is a source-only showcase. It does not include firmware images, compiled EFI applications, host inventory reports, raw table captures, or device identifiers.

## UEFI module

`SmbiosOverridePkg/SmbiosOverride.c` uses the EDK II SMBIOS protocol to *attempt* updates to strings on existing Type 1, 2, and 3 records. Its manufacturer, product, and serial values are fixed, synthetic test strings. The source does not modify the Type 1 UUID, write firmware storage, or implement persistence across reboot.

The module has an artifact note reporting a RELEASE X64 build, but no hardware execution was validated. The code does not check individual `UpdateString` results, so its success return value is not proof that all string updates were accepted. Firmware may reject or later rebuild the records.

The `.inf` and `.dsc` files declare EDK II MdePkg and library dependencies. EDK II itself is not included here.

## Offline test generator

`synthetic/generator.py` creates deterministic SMBIOS table bytes from a seed without reading or changing host firmware. `synthetic/test_generator.py` covers 10,000 seeds, structure types, references, and malformed data. Run from the `synthetic` directory with `py -3 -m unittest -v`.

## Provenance

The UEFI module and synthetic generator were extracted from local project artifacts. No third-party EDK II source or proprietary firmware is included. No license is asserted for these local source files.
