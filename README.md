# SMBIOS Synthetic UEFI Lab

This project combines an EDK II UEFI application for selected SMBIOS string updates with a Python generator for deterministic synthetic SMBIOS tables. It covers protocol integration, structure parsing, reference validation, and reproducible offline tests.

## Source map

| Path | Responsibility |
| --- | --- |
| `SmbiosOverridePkg/SmbiosOverride.c` | Locates the UEFI SMBIOS protocol, enumerates selected record types, attempts string updates, prints an aggregate result |
| `SmbiosOverridePkg/SmbiosOverride.inf` | Declares the UEFI application entry point, source, MdePkg dependency, libraries, and protocol GUID |
| `SmbiosOverridePkg/SmbiosOverride.dsc` | Declares an X64 EDK II platform build and library mappings |
| `synthetic/generator.py` | Builds, parses, and validates deterministic synthetic SMBIOS structure bytes |
| `synthetic/test_generator.py` | Exercises seeds, identity variation, malformed input, terminators, duplicate handles, and references |

The source tree contains the application module, EDK II build declarations, synthetic generator, and tests.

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

The UEFI module and Python fixture provide separate paths for protocol integration and structural validation.
## UEFI module: control flow

`SmbiosOverrideEntry` calls `gBS->LocateProtocol` for `gEfiSmbiosProtocolGuid`. If the protocol is unavailable, it prints the failure status and returns it. For each target type, it resets the handle to `SMBIOS_HANDLE_PI_RESERVED` and calls `GetNext` for the first matching record. The code then casts the returned record header to the matching Type 1, 2, or 3 structure and calls a helper that forwards nonzero string indices to `EFI_SMBIOS_PROTOCOL.UpdateString`. A zero index returns `EFI_NOT_FOUND` from the helper.

| SMBIOS type | Record | Fields passed to `UpdateString` | Value source |
| --- | --- | --- | --- |
| 1 | System Information | Manufacturer, ProductName, SerialNumber | Fixed synthetic strings |
| 2 | Baseboard Information | Manufacturer, ProductName, SerialNumber | Fixed synthetic strings |
| 3 | System Enclosure | Manufacturer, SerialNumber | Fixed synthetic strings |

The compiled-in values include `Test Systems`, `Test Platform 1585`, and serials prefixed `TEST-SYS`, `TEST-BRD`, and `TEST-CHS`. The module uses fixed demonstration values and targets the first matching record of each type.

`Result` begins as `EFI_NOT_FOUND` and is set to `EFI_SUCCESS` whenever one of the three target records is found. The printed aggregate result records whether a matching target type was encountered.

### Build context

The `.inf` declares `MODULE_TYPE = UEFI_APPLICATION`, `ENTRY_POINT = SmbiosOverrideEntry`, and MdePkg headers and libraries. The `.dsc` declares X64 support and DEBUG/RELEASE build targets with MdePkg library implementations. Building these declarations uses an EDK II checkout with MdePkg and a compatible X64 toolchain. A local artifact note records a RELEASE X64 build.

## Offline generator: data model

`synthetic/generator.py` uses Python's standard `random`, `struct`, and `uuid` modules. `generate(seed)` creates one deterministic synthetic machine image: the same seed yields the same bytes, while changing the seed changes generated identity strings and the UUID. Its records and identity strings derive from the supplied seed. The generator produces 34 structures across 31 supported types:

`0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 26, 27, 28, 29, 32, 34, 35, 36, 39, 41, 43, 44, 45, 127`.

Some types appear more than once, such as caches and memory devices. `record()` writes the 4-byte SMBIOS structure header, formatted data, ASCII string area, and double-null terminator. `parse()` walks the byte sequence and rejects unknown types, truncated headers or records, non-ASCII strings, missing string termination, and bytes trailing Type 127. `validate()` additionally requires a Type 127 end record, unique handles, and valid cross-record references of the expected type where one is specified. It checks references in Types 2, 4, 14, 17, 19, 20, 27, 35, 39, 44, and 45.

The generator uses symbolic and seed-derived test labels, component-specific synthetic serials, and a seed-derived UUID. The fixture and validator exercise the structural rules implemented in this source.

## Tests and reproducibility

From the `synthetic` directory:

```powershell
py -3 -m unittest -v
```

The published tree's six tests passed. They generate and validate 10,000 seeds, check byte reproducibility for boundary seeds, confirm seed-specific identity variation, inspect component serial separation, and deliberately corrupt headers, terminators, handles, and cross-record references to verify rejection. The suite runs the Python generator and validator offline.

## Provenance

The UEFI module and generator come from local experimental artifacts. The C module uses EDK II protocol and library interfaces. The published files contain the project-specific source and its offline tests.
