# SMBIOS Synthetic UEFI Lab

An experimental UEFI application attempts to update selected SMBIOS strings, paired with a separate Python generator for synthetic SMBIOS structure tables. The two parts explore the same data format from different angles: the C module calls firmware's SMBIOS protocol, while the Python code generates and validates bytes entirely offline.

## Project components

| Component | Purpose | Verified scope |
| --- | --- | --- |
| `SmbiosOverridePkg/SmbiosOverride.c` | UEFI application using `EFI_SMBIOS_PROTOCOL` | Attempts string updates on existing Type 1, 2, and 3 records |
| `SmbiosOverridePkg/*.inf`, `*.dsc` | EDK II module and platform declarations | X64 UEFI application configuration with MdePkg dependencies |
| `synthetic/generator.py` | Deterministic synthetic table generator | Produces 34 structures covering 31 supported types, including Type 127 |
| `synthetic/test_generator.py` | Offline validation tests | 10,000 seeds plus malformed-data and reference checks |

## UEFI module behavior

The module locates `gEfiSmbiosProtocolGuid`, fetches the first matching System Information (Type 1), Baseboard Information (Type 2), and System Enclosure (Type 3) records, then calls `UpdateString` for their manufacturer, product, and serial-number fields where present. Values are fixed, visibly synthetic test strings such as `Test Systems` and `TEST-SYS-20261205-001`.

The source does not alter the Type 1 UUID, randomize identifiers, write firmware storage, or implement persistence. It records overall success when a target record is found, but does not check each `UpdateString` result. Consequently, the printed result does not prove that every requested field changed. Firmware can also reject changes or rebuild records later.

A local artifact note reported a RELEASE X64 build. No execution on the target hardware was validated. This repository contains source, not the compiled EFI application or a hardware deployment procedure.

## Offline synthetic data

`generate(seed)` constructs a deterministic byte sequence with synthetic identity strings and a seed-derived UUID. It does not read the host's SMBIOS tables or contact firmware. The generator validates record layout, structure references, string indices, reserved handles, and termination before returning bytes. The seed can reproduce a fixture for debugging.

From the `synthetic` directory, run:

```powershell
py -3 -m unittest -v
```

The six tests passed in the isolated published source tree. They exercise 10,000 seeds, reproducibility, structure coverage, cross-record references, and several malformed inputs. They establish the offline generator's behavior; they do not validate firmware execution.

## Dependencies and boundaries

The C module refers to EDK II MdePkg headers and library classes. EDK II source is not bundled. The Python generator uses the standard library. Host inventory exports, raw captures, binaries, logs, certificates, and real hardware identifiers are excluded from this repository. No license is asserted for the local source files.

