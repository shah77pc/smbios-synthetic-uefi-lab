"""Raw synthetic SMBIOS table generator. Never accesses firmware."""
import random, struct, uuid

SUPPORTED_TYPES = (0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 26, 27, 28, 29, 32, 34, 35, 36, 39, 41, 43, 44, 45, 127)
NA = 0xffff

class SyntheticIdentity:
    """Deterministic identity values scoped to one generated test machine."""
    def __init__(self, rng):
        self._rng = rng

    def token(self, prefix):
        return f"{prefix}-{self._rng.getrandbits(48):012X}"

    def serial(self, prefix="SYN"):
        return self.token(prefix)

def record(t, handle, formatted=b"", strings=()):
    if t not in SUPPORTED_TYPES: raise ValueError(f"unsupported type {t}")
    out = bytearray(struct.pack("<BBH", t, len(formatted)+4, handle) + formatted)
    for s in strings: out += s.encode("ascii") + b"\0"
    out += b"\0" if strings else b"\0\0"
    return bytes(out)

def generate(seed):
    r=random.Random(seed); identity=SyntheticIdentity(r)
    uid=uuid.UUID(int=r.getrandbits(128)).bytes_le
    hs={"bios":0,"sys":0x100,"board":0x200,"case":0x300,"cpu":0x400,"l1":0x700,"l2":0x701,"l3":0x702,"array":0x1000,"d0":0x1100,"d1":0x1101,"map":0x1300,"boot":0x2000,"end":0x7f00}
    system_serial=identity.serial("SYS")
    rows=[
      record(0,hs["bios"],struct.pack("<BBHBBQBBBBH",1,2,0xe000,3,0,0,0,0,3,6,32),(identity.token("BIOS-VENDOR"),identity.token("BIOS-VERSION"),"01/01/2025")),
      record(1,hs["sys"],struct.pack("<BBBB16sBBB",1,2,3,4,uid,6,5,6),(identity.token("SYSTEM-MFR"),identity.token("SYSTEM-PRODUCT"),identity.token("SYSTEM-VERSION"),system_serial,identity.token("SYSTEM-SKU"),identity.token("SYSTEM-FAMILY"))),
      record(3,hs["case"],struct.pack("<BBBBBBBBI4B",1,3,2,3,4,3,3,3,0,0,1,0,0),(identity.token("CHASSIS-MFR"),identity.token("CHASSIS-VERSION"),identity.serial("CHASSIS"),identity.token("CHASSIS-ASSET"))),
      record(2,hs["board"],struct.pack("<BBBBBBBHBB",1,2,3,4,5,9,6,hs["case"],10,0),(identity.token("BOARD-MFR"),identity.token("BOARD-PRODUCT"),identity.token("BOARD-VERSION"),identity.serial("BOARD"),identity.token("BOARD-ASSET"),identity.token("BOARD-LOCATION"))),
    ]
    for key,level,size in (("l1",0,256),("l2",1,2048),("l3",2,16384)):
      rows.append(record(7,hs[key],struct.pack("<BHHHHHBBBBII",1,0x180+level,size,size,0x20,0x20,0,5,5,8,size,size),(identity.token(key.upper()+"-CACHE"),)))
    rows += [
      record(4,hs["cpu"],struct.pack("<BBBBQBBHHHBBHHHBBBBHHHH",1,3,0xc6,2,r.getrandbits(64),3,0x8c,120,4800,3600,0x41,0x41,hs["l1"],hs["l2"],hs["l3"],4,5,6,8,0xfc,0xc6,8,16),(identity.token("CPU-SOCKET"),identity.token("CPU-MFR"),identity.token("CPU-VERSION"),identity.serial("CPU"),identity.token("CPU-ASSET"),identity.token("CPU-PART"))),
      record(16,hs["array"],struct.pack("<BBBIHBQ",3,3,3,64*1024*1024,NA,2,0)),
    ]
    for key,loc in (("d0","DIMM_A0"),("d1","DIMM_B0")):
      rows.append(record(17,hs[key],struct.pack("<HHHHHBBBBBHHBBBBB",hs["array"],NA,64,64,8192,9,0,1,2,0x1a,0,3200,3,4,5,6,2),(identity.token(loc),identity.token("BANK"),identity.token("RAM-MFR"),identity.serial("DIMM"),identity.token("RAM-ASSET"),identity.token("RAM-PART"))))
    rows += [
      record(8,0x0800,struct.pack("<BBBBB",1,0x0f,2,0x0f,0x10),(identity.token("PORT-INTERNAL"),identity.token("PORT-EXTERNAL"))),
      record(9,0x0900,struct.pack("<BBBBBHBB",1,0xa5,0x0d,3,4,1,0x04,0x01),(identity.token("SLOT"),)),
      record(10,0x0a00,struct.pack("<BBBB",0x85,1,0x07,2),(identity.token("ONBOARD-NET"),identity.token("ONBOARD-AUDIO"))),
      record(11,0x0b00,struct.pack("<B",2),("OEM synthetic record",f"Seed {seed}")),
      record(12,0x0c00,struct.pack("<B",2),("Config option A","Config option B")),
      record(13,0x0d00,struct.pack("<BB15sB",2,1,bytes(15),1),("en|US|iso8859-1","fr|FR|iso8859-1")),
      record(14,0x0e00,struct.pack("<BBH",1,4,hs["cpu"]),("Synthetic Group",)),
      record(19,hs["map"],struct.pack("<IIHBQ",0,16*1024*1024-1,hs["array"],2,0)),
      record(20,0x1400,struct.pack("<IIHHBBBQQ",0,8*1024*1024-1,hs["d0"],hs["map"],1,1,1,0,0)),
      record(26,0x1a00,struct.pack("<BBHHHHHIH",1,0x63,12000,9000,10,50,100,0,11000),(identity.token("VOLTAGE-PROBE"),)),
      record(27,0x1b00,struct.pack("<HBBIHB",0x1a00,0x63,1,0,1800,1),(identity.token("COOLING-DEVICE"),)),
      record(28,0x1c00,struct.pack("<BBHHHHHIH",1,0x63,3731,2731,1,5,10,0,3101),(identity.token("TEMP-PROBE"),)),
      record(29,0x1d00,struct.pack("<BBHHHHHIH",1,0x63,20000,0,10,50,100,0,2500),(identity.token("CURRENT-PROBE"),)),
      record(34,0x2200,struct.pack("<BBIB",1,0x0b,0x2e,0x03),(identity.token("MGMT-DEVICE"),)),
      record(36,0x2400,struct.pack("<HHHHHH",9000,12000,2731,3731,0,20000)),
      record(35,0x2300,struct.pack("<BHHH",1,0x2200,hs["cpu"],0x2400),(identity.token("MGMT-COMPONENT"),)),
      record(39,0x2700,struct.pack("<8BHHHHH",1,1,2,3,4,5,6,7,500,0x0d02,0x1a00,0x1b00,0x1d00),(identity.token("PSU-LOCATION"),identity.token("PSU-DEVICE"),identity.token("PSU-MFR"),identity.serial("PSU"),identity.token("PSU-ASSET"),identity.token("PSU-PART"),identity.token("PSU-REV"))),
      record(41,0x2900,struct.pack("<BBBHBB",1,0x85,1,0,2,0),(identity.token("ONBOARD-DEVICE"),)),
      record(43,0x2b00,struct.pack(">4sBB",b"SYN0",2,0)+struct.pack("<IIBQI",1,0,1,0x0c,0),("Synthetic TPM",)),
      record(44,0x2c00,struct.pack("<HBBH",hs["cpu"],4,1,0)),
      record(45,0x2d00,struct.pack("<BBBBBBBQHBBH",1,2,0,3,0,4,5,16*1024*1024,0x0003,1,1,hs["bios"]),(identity.token("FW-NAME"),identity.token("FW-VERSION"),identity.serial("FW-ID"),"01/01/2025",identity.token("FW-MFR"))),
      record(32,hs["boot"],bytes(7)),record(127,hs["end"]),
    ]
    blob=b"".join(rows); validate(blob); return blob

def parse(blob):
    out=[]; p=0
    while p<len(blob):
      if p+4>len(blob): raise ValueError("truncated header")
      t,n,h=struct.unpack_from("<BBH",blob,p)
      if t not in SUPPORTED_TYPES: raise ValueError(f"unsupported type {t}")
      if n<4 or p+n>len(blob): raise ValueError("invalid length")
      q=p+n; had_string=False
      while True:
        z=blob.find(b"\0",q)
        if z<0: raise ValueError("unterminated strings")
        if z==q:
          q += 1 if had_string else 2
          if q>len(blob): raise ValueError("unterminated strings")
          break
        blob[q:z].decode("ascii"); q=z+1; had_string=True
      out.append((t,h,blob[p+4:p+n])); p=q
      if t==127:
        if p!=len(blob): raise ValueError("trailing bytes")
        break
    return out

def validate(blob):
    rows=parse(blob)
    if not rows or rows[-1][0]!=127: raise ValueError("missing type 127")
    by={h:(t,f) for t,h,f in rows}
    if len(by)!=len(rows): raise ValueError("duplicate handle")
    refs=[]
    for t,h,f in rows:
      if t==2: refs.append((h,struct.unpack_from("<H",f,7)[0],3))
      elif t==4: refs += [(h,struct.unpack_from("<H",f,o)[0],7) for o in (22,24,26)]
      elif t==14:
        if (len(f)-1)%3: raise ValueError("invalid type 14 items")
        refs += [(h,struct.unpack_from("<H",f,o+1)[0],f[o]) for o in range(1,len(f),3)]
      elif t==17: refs.append((h,struct.unpack_from("<H",f,0)[0],16))
      elif t==19: refs.append((h,struct.unpack_from("<H",f,8)[0],16))
      elif t==20: refs += [(h,struct.unpack_from("<H",f,o)[0],want) for o,want in ((8,17),(10,19))]
      elif t==27: refs.append((h,struct.unpack_from("<H",f,0)[0],26))
      elif t==35: refs += [(h,struct.unpack_from("<H",f,o)[0],want) for o,want in ((1,34),(5,36))]
      elif t==39: refs += [(h,struct.unpack_from("<H",f,o)[0],want) for o,want in ((12,26),(14,27),(16,29))]
      elif t==44: refs.append((h,struct.unpack_from("<H",f,0)[0],4))
      elif t==45:
        count=f[18]
        if len(f)!=19+2*count: raise ValueError("invalid type 45 associations")
        refs += [(h,struct.unpack_from("<H",f,19+2*i)[0],None) for i in range(count)]
    for owner,target,want in refs:
      if target!=NA and (target not in by or (want is not None and by[target][0]!=want)): raise ValueError(f"bad reference {owner:04x}->{target:04x}")
    return rows
