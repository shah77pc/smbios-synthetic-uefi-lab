#include <Uefi.h>
#include <IndustryStandard/SmBios.h>
#include <Protocol/Smbios.h>
#include <Library/UefiBootServicesTableLib.h>
#include <Library/UefiLib.h>

STATIC CHAR8 mManufacturer[] = "Test Systems";
STATIC CHAR8 mProduct[]      = "Test Platform 1585";
STATIC CHAR8 mSystemSerial[] = "TEST-SYS-20261205-001";
STATIC CHAR8 mBoardSerial[]  = "TEST-BRD-20261205-001";
STATIC CHAR8 mChassisSerial[]= "TEST-CHS-20261205-001";


STATIC
EFI_STATUS
UpdateString (
  IN EFI_SMBIOS_PROTOCOL *Smbios,
  IN EFI_SMBIOS_HANDLE Handle,
  IN SMBIOS_TABLE_STRING StringNumber,
  IN CHAR8 *Value
  )
{
  UINTN Index;
  if (StringNumber == 0) {
    return EFI_NOT_FOUND;
  }
  Index = StringNumber;
  return Smbios->UpdateString (Smbios, &Handle, &Index, Value);
}

EFI_STATUS
EFIAPI
SmbiosOverrideEntry (
  IN EFI_HANDLE ImageHandle,
  IN EFI_SYSTEM_TABLE *SystemTable
  )
{
  EFI_SMBIOS_PROTOCOL *Smbios;
  EFI_SMBIOS_HANDLE Handle;
  EFI_SMBIOS_TYPE Type;
  EFI_SMBIOS_TABLE_HEADER *Record;
  EFI_STATUS Status;
  EFI_STATUS Result;

  (VOID)ImageHandle;
  (VOID)SystemTable;
  Status = gBS->LocateProtocol (&gEfiSmbiosProtocolGuid, NULL, (VOID **)&Smbios);
  if (EFI_ERROR (Status)) {
    Print (L"SMBIOS protocol unavailable: %r\n", Status);
    return Status;
  }

  Result = EFI_NOT_FOUND;
  Handle = SMBIOS_HANDLE_PI_RESERVED;
  Type = SMBIOS_TYPE_SYSTEM_INFORMATION;
  Status = Smbios->GetNext (Smbios, &Handle, &Type, &Record, NULL);
  if (!EFI_ERROR (Status)) {
    SMBIOS_TABLE_TYPE1 *T1 = (SMBIOS_TABLE_TYPE1 *)Record;
    UpdateString (Smbios, Handle, T1->Manufacturer, mManufacturer);
    UpdateString (Smbios, Handle, T1->ProductName, mProduct);
    UpdateString (Smbios, Handle, T1->SerialNumber, mSystemSerial);
    Result = EFI_SUCCESS;
  }

  Handle = SMBIOS_HANDLE_PI_RESERVED;
  Type = SMBIOS_TYPE_BASEBOARD_INFORMATION;
  Status = Smbios->GetNext (Smbios, &Handle, &Type, &Record, NULL);
  if (!EFI_ERROR (Status)) {
    SMBIOS_TABLE_TYPE2 *T2 = (SMBIOS_TABLE_TYPE2 *)Record;
    UpdateString (Smbios, Handle, T2->Manufacturer, mManufacturer);
    UpdateString (Smbios, Handle, T2->ProductName, mProduct);
    UpdateString (Smbios, Handle, T2->SerialNumber, mBoardSerial);
    Result = EFI_SUCCESS;
  }

  Handle = SMBIOS_HANDLE_PI_RESERVED;
  Type = SMBIOS_TYPE_SYSTEM_ENCLOSURE;
  Status = Smbios->GetNext (Smbios, &Handle, &Type, &Record, NULL);
  if (!EFI_ERROR (Status)) {
    SMBIOS_TABLE_TYPE3 *T3 = (SMBIOS_TABLE_TYPE3 *)Record;
    UpdateString (Smbios, Handle, T3->Manufacturer, mManufacturer);
    UpdateString (Smbios, Handle, T3->SerialNumber, mChassisSerial);
    Result = EFI_SUCCESS;
  }

  Print (L"SMBIOS override result: %r\n", Result);
  return Result;
}
