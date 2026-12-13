# SMBIOS Synthetic UEFI Lab

This repository contains two related experiments around SMBIOS structure data: an EDK II UEFI application that attempts to replace selected strings on existing firmware-provided records, and a Python generator that creates synthetic SMBIOS byte tables offline. The Python part does not call firmware or inspect the host machine. The UEFI part has a reported X64 build, but no validated hardware run or confirmed persistent result.

## Source map

| Path | Responsibility |
| --- | --- |
| `SmbiosOverridePkg/SmbiosOverride.c` | Locates the UEFI SMBIOS protocol, enumerates selected record types, attempts string updates, prints an aggregate result |
| `SmbiosOverridePkg/SmbiosOverride.inf` | Declares the UEFI application entry point, source, MdePkg dependency, libraries, and protocol GUID |
| `SmbiosOverridePkg/SmbiosOverride.dsc` | Declares an X64 EDK II platform build and library mappings |
| `synthetic/generator.py` | Builds, parses, and validates deterministic synthetic SMBIOS structure bytes |
| `synthetic/test_generator.py` | Exercises seeds, identity variation, malformed input, terminators, duplicate handles, and references |

The repository contains only source and documentation. It does not contain EDK II source, a compiled EFI program, a firmware image, host inventory, a raw hardware capture, real device identifiers, logs, or certificates.

```mermaid
flowchart LR
    subgraph UEFI[UEFI application]
      E[SmbiosOverrideEntry] --> P[Locate SMBIOS protocol]
      P --> G[GetNext: first Type 1, 2, and 3 records]
      G --> U[UpdateString attempts with fixed test values]
    end
    subgraph Offline[Python offline fixture]
      Seed[Integer seed] --> Gen[generate: synthetic records]
      Gen --> Parse[parse: structure boundaries]
      Parse --> Val[validate: handles and references]
      Val --> Tests[unittest: seed and corruption cases]
    end
```

The offline fixture is separate from the UEFI application; passing Python tests does not prove firmware behavior.
## UEFI module: control flow

`SmbiosOverrideEntry` calls `gBS->LocateProtocol` for `gEfiSmbiosProtocolGuid`. If the protocol is unavailable, it prints the failure status and returns it. For each target type, it resets the handle to `SMBIOS_HANDLE_PI_RESERVED` and calls `GetNext` for the first matching record. The code then casts the returned record header to the matching Type 1, 2, or 3 structure and calls a helper that forwards nonzero string indices to `EFI_SMBIOS_PROTOCOL.UpdateString`. A zero index returns `EFI_NOT_FOUND` from the helper.

| SMBIOS type | Record | Fields passed to `UpdateString` | Value source |
| --- | --- | --- | --- |
| 1 | System Information | Manufacturer, ProductName, SerialNumber | Fixed synthetic strings |
| 2 | Baseboard Information | Manufacturer, ProductName, SerialNumber | Fixed synthetic strings |
| 3 | System Enclosure | Manufacturer, SerialNumber | Fixed synthetic strings |

The compiled-in values include `Test Systems`, `Test Platform 1585`, and serials prefixed `TEST-SYS`, `TEST-BRD`, and `TEST-CHS`. They are demonstration values, not values read from a real machine. The module targets only the first matching record of each type. It does not create a missing record or change the Type 1 UUID, other SMBIOS types, firmware storage, or persistence behavior.

`Result` begins as `EFI_NOT_FOUND` and is set to `EFI_SUCCESS` whenever one of the three target records is found. Individual `UpdateString` return values are ignored, including a helper's `EFI_NOT_FOUND` for zero string indices. The final printed result therefore means a record was encountered, not that all strings changed. Firmware may reject the calls or later rebuild the table. The source has no read-back comparison to prove an update.

### Build context and limits

The `.inf` declares `MODULE_TYPE = UEFI_APPLICATION`, `ENTRY_POINT = SmbiosOverrideEntry`, and MdePkg headers and libraries. The `.dsc` declares X64 support and DEBUG/RELEASE build targets with MdePkg library implementations. An EDK II checkout and compatible X64 toolchain would be required to build from these declarations; those dependencies are not copied into this repository. A local artifact note reported a RELEASE X64 build, but this publication did not rerun it. No hardware execution was validated. There are no install, boot, or flash instructions here.

## Offline generator: data model

`synthetic/generator.py` uses Python's standard `random`, `struct`, and `uuid` modules. `generate(seed)` creates one deterministic synthetic machine image: the same seed yields the same bytes, while changing the seed changes generated identity strings and the UUID. It does not read platform firmware, operating-system SMBIOS output, or hardware identifiers. The generator produces 34 structures across 31 supported types:

`0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 26, 27, 28, 29, 32, 34, 35, 36, 39, 41, 43, 44, 45, 127`.

Some types appear more than once, such as caches and memory devices. `record()` writes the 4-byte SMBIOS structure header, formatted data, ASCII string area, and double-null terminator. `parse()` walks the byte sequence and rejects unknown types, truncated headers or records, non-ASCII strings, missing string termination, and bytes trailing Type 127. `validate()` additionally requires a Type 127 end record, unique handles, and valid cross-record references of the expected type where one is specified. It checks references in Types 2, 4, 14, 17, 19, 20, 27, 35, 39, 44, and 45.

The generator uses symbolic and seed-derived test labels, component-specific synthetic serials, and a seed-derived UUID. It is a table-format test fixture, not a host inventory replacement. Its own validator checks the structural rules implemented in this source; it is not a claim of full SMBIOS specification compliance across every field or firmware implementation.

## Tests and reproducibility

From the `synthetic` directory:

```powershell
py -3 -m unittest -v
```

The published tree's six tests passed. They generate and validate 10,000 seeds, check byte reproducibility for boundary seeds, confirm seed-specific identity variation, inspect component serial separation, and deliberately corrupt headers, terminators, handles, and cross-record references to verify rejection. The suite is entirely offline. It does not execute `SmbiosOverride.c` or prove that any physical firmware accepts string changes.

## Scope and provenance

The UEFI module and generator were extracted from local experimental artifacts. The module uses EDK II protocol and library interfaces; upstream EDK II implementation source is not included. No license is asserted for these local source files. The confirmed behavior is what the source and offline tests show. Build success comes from a local artifact note, and hardware behavior remains unverified.
